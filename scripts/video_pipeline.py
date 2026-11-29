#!/usr/bin/env python3
"""Initialize, assemble, and verify native 3D video jobs of up to 180 seconds.

Requires Python, Pillow, NumPy, FFmpeg, and ffprobe. Source paths are data;
commands are passed as argv arrays. See references/production.md for the schema.
"""
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
from string import Formatter
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import time


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as file:
        for chunk in iter(lambda: file.read(1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def dimensions(job):
    video = job['video']
    seconds, fps = float(video['duration_seconds']), video['fps']
    width, height = video['width'], video['height']
    if not math.isfinite(seconds) or not 0 < seconds <= 180:
        raise ValueError('duration_seconds must be greater than zero and at most 180')
    if type(fps) is not int or not 1 <= fps <= 120:
        raise ValueError('fps must be an integer from 1 to 120')
    if any(type(x) is not int or not 16 <= x <= 8192 or x % 2 for x in (width, height)):
        raise ValueError('Use even native dimensions between 16 and 8192')
    count = round(seconds*fps)
    if count < 1 or abs(count-seconds*fps) > 1e-6:
        raise ValueError('Duration must correspond to an exact integer frame count')
    return width, height, fps, count, seconds


def resolve(root, value):
    p = Path(value)
    return p if p.is_absolute() else root/p


def frame_path(root, pattern, frame):
    fields = list(Formatter().parse(pattern))
    if not any(field == 'frame' for _, field, _, _ in fields):
        raise ValueError('Frame pattern must contain a {frame:06d} field')
    if any(field not in (None, 'frame') or conversion for _, field, _, conversion in fields):
        raise ValueError('Only the frame formatting field is supported')
    return resolve(root, pattern.format(frame=frame))


def probe(path, count=False):
    command = ['ffprobe', '-v', 'error']
    if count:
        command.append('-count_frames')
    return json.loads(subprocess.check_output(command+[
        '-show_streams', '-show_format', '-of', 'json', str(path)], text=True))


def init_job(args):
    job = {'schema_version': 1, 'title': args.title,
           'video': {'duration_seconds': args.seconds, 'fps': args.fps,
                     'width': args.width, 'height': args.height},
           'look': {'shading': 'toon', 'outlines': True, 'detail': 'hero'},
           'source': {'mode': 'sequence', 'pattern': 'frames/beauty/frame_{frame:06d}.png'},
           'audio': {'mode': 'sfx_only', 'path': 'audio/sfx.wav'},
           'annotations': {'pattern': None, 'frame_offset': -1}}
    dimensions(job)
    root = Path(args.directory).resolve()
    root.mkdir(parents=True, exist_ok=False)
    for name in ('source', 'assets', 'audio', 'frames/beauty', 'frames/annotations', 'qa', 'output'):
        (root/name).mkdir(parents=True)
    write_json(root/'job.json', job)
    print(root/'job.json')


class NativeFrames:
    def __init__(self, root, job):
        self.root, self.job = root, job
        self.w, self.h, self.fps, self.count, _ = dimensions(job)
        self.source = job['source']
        self.fingerprints = {}
        self.shots = self.source.get('shots', [])
        if self.source['mode'] == 'layers':
            cursor = 1
            for shot in self.shots:
                if type(shot['first']) is not int or type(shot['last']) is not int:
                    raise ValueError('Shot frame boundaries must be integers')
                if shot['first'] != cursor or shot['last'] < cursor:
                    raise ValueError('Shots must cover the timeline in order, without gaps or overlap')
                if not shot.get('layer_pattern') and not shot.get('intentional_hold'):
                    raise ValueError('A static plate shot needs an explicit intentional_hold reason')
                cursor = shot['last']+1
            if cursor != self.count+1:
                raise ValueError('Shot coverage differs from the requested frame count')
        elif self.source['mode'] != 'sequence':
            raise ValueError('source.mode must be sequence or layers')

    def image(self, path, native=True, opaque=False):
        from PIL import Image
        with Image.open(path) as file:
            file.load()
            im = file.convert('RGBA')
        if native and im.size != (self.w, self.h):
            raise ValueError(f'Refusing to resize a non-native frame: {path} {im.size}')
        if opaque and im.getchannel('A').getextrema() != (255, 255):
            raise ValueError(f'Expected an opaque background/full frame: {path}')
        return im

    @lru_cache(maxsize=4)
    def background(self, path):
        return self.image(path, opaque=True)

    def get(self, frame, variant):
        from PIL import Image
        import numpy as np
        if self.source['mode'] == 'sequence':
            im = self.image(frame_path(self.root, self.source['pattern'], frame), opaque=True)
        else:
            shot = next(s for s in self.shots if s['first'] <= frame <= s['last'])
            im = self.background(resolve(self.root, shot['background'])).copy()
            if shot.get('layer_pattern'):
                path = frame_path(self.root, shot['layer_pattern'], frame)
                meta_path = frame_path(self.root, shot['metadata_pattern'], frame) if shot.get('metadata_pattern') else path.with_suffix('.json')
                meta = read_json(meta_path)
                if meta['base_resolution'] != [self.w, self.h] or meta.get('pixel_scale', 1) != 1:
                    raise ValueError(f'Non-native layer: {path}')
                if meta.get('alpha_mode', 'straight').lower() not in ('straight', 'unassociated'):
                    raise ValueError('Convert premultiplied input deliberately before this compositor')
                x0, y0, x1, y1 = meta['bbox_top_left']
                if any(type(x) is not int for x in (x0, y0, x1, y1)) or not (0 <= x0 < x1 <= self.w and 0 <= y0 < y1 <= self.h):
                    raise ValueError(f'Invalid layer bounds: {meta_path}')
                layer = self.image(path, native=False)
                if layer.size != (x1-x0, y1-y0):
                    raise ValueError(f'Crop metadata and image dimensions differ: {path}')
                fingerprint = meta.get('source_fingerprint')
                key = shot['layer_pattern']
                expected = shot.get('source_fingerprint', self.fingerprints.setdefault(key, fingerprint))
                if fingerprint != expected:
                    raise ValueError(f'Missing or mixed source versions: {path}')
                feather = meta.get('composite_feather_pixels', 0)
                if type(feather) is not int or feather < 0:
                    raise ValueError('composite_feather_pixels must be a nonnegative integer')
                if feather:
                    w, h = layer.size
                    xx = np.minimum(np.arange(w), np.arange(w)[::-1])
                    yy = np.minimum(np.arange(h), np.arange(h)[::-1])
                    mask = np.minimum(np.clip(xx/feather, 0, 1)[None, :], np.clip(yy/feather, 0, 1)[:, None])
                    alpha = np.asarray(layer.getchannel('A'), dtype=np.float32)
                    layer.putalpha(Image.fromarray(np.round(alpha*mask).astype(np.uint8)))
                im.alpha_composite(layer, (x0, y0))
        if variant == 'annotated':
            annotation_config = self.job.get('annotations', {})
            pattern = annotation_config.get('pattern')
            if not pattern:
                raise ValueError('An annotated output needs an explicit transparent PNG sequence')
            offset = annotation_config.get('frame_offset', -1)
            if type(offset) is not int or frame+offset < 0:
                raise ValueError('Annotation frame_offset must map to nonnegative integer indices')
            im.alpha_composite(self.image(frame_path(self.root, pattern, frame+offset)))
        return im.convert('RGB')


def verify(job, path, report_path, decode=True):
    width, height, fps, count, seconds = dimensions(job)
    info = probe(path, count=True)
    videos = [s for s in info['streams'] if s['codec_type'] == 'video']
    audios = [s for s in info['streams'] if s['codec_type'] == 'audio']
    if len(videos) != 1:
        raise ValueError('Expected exactly one video stream')
    video = videos[0]
    tolerance = max(1/fps, .025)
    mode = job.get('audio', {}).get('mode', 'none')
    checks = {'native_dimensions': [video['width'], video['height']] == [width, height],
              'frame_count': int(video.get('nb_read_frames', -1)) == count,
              'frame_rate': Fraction(video['avg_frame_rate']) == fps,
              'video_duration': abs(float(video['duration'])-seconds) <= .001,
              'container_duration': abs(float(info['format']['duration'])-seconds) <= tolerance,
              'h264_yuv420p': video['codec_name'] == 'h264' and video['pix_fmt'] == 'yuv420p',
              'audio_presence': len(audios) == (0 if mode == 'none' else 1)}
    if audios:
        audio = audios[0]
        checks.update(audio_duration=abs(float(audio['duration'])-seconds) <= tolerance,
                      audio_aac_stereo_48k=audio['codec_name'] == 'aac' and audio['sample_rate'] == '48000' and audio['channels'] == 2)
    if not all(checks.values()):
        write_json(report_path, {'passed': False, 'checks': checks, 'probe': info})
        raise ValueError(f'Output verification failed: {checks}')
    if decode:
        result = subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-xerror', '-i', str(path), '-f', 'null', '-'], capture_output=True, text=True)
        checks['full_decode'] = result.returncode == 0 and not result.stderr.strip()
        if not checks['full_decode']:
            write_json(report_path, {'passed': False, 'checks': checks, 'decode_error': result.stderr})
            raise ValueError('Full output decode failed')
    result = {'passed': True, 'file': str(Path(path).resolve()), 'bytes': Path(path).stat().st_size,
              'sha256': sha256_file(path),
              'checks': checks, 'probe': info,
              'scope': 'Stream/decode checks only; inspect geometry, style, motion, overlays and audio separately.'}
    write_json(report_path, result)
    return result


def assemble(args):
    job_path = Path(args.job).resolve()
    root, job = job_path.parent, read_json(job_path)
    width, height, fps, count, seconds = dimensions(job)
    if args.threads < 1:
        raise ValueError('threads must be positive')
    source = NativeFrames(root, job)
    output = resolve(root, args.output or f'output/{args.variant}.mp4')
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and not args.overwrite:
        raise FileExistsError(f'Choose a new output or pass --overwrite intentionally: {output}')
    qa = root/'qa'
    qa.mkdir(exist_ok=True)
    audio = job.get('audio', {'mode': 'none'})
    mode = audio['mode']
    if mode not in ('none', 'sfx_only', 'voiceover'):
        raise ValueError('audio.mode must be none, sfx_only, or explicitly requested voiceover')
    audio_path = resolve(root, audio['path']) if mode != 'none' else None
    if audio_path:
        audio_info = probe(audio_path)
        if not any(x['codec_type'] == 'audio' for x in audio_info['streams']):
            raise ValueError('The supplied audio input contains no audio stream')
        if abs(float(audio_info['format']['duration'])-seconds) > max(1/fps, .025):
            raise ValueError('Mix/pad/trim audio intentionally to the timeline before assembly')
    stage = qa/(output.stem+'.visual-stage.mp4')
    command = ['ffmpeg', '-hide_banner', '-loglevel', 'warning', '-y',
               '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{width}x{height}',
               '-framerate', str(fps), '-i', 'pipe:0', '-an',
               '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
               '-frames:v', str(count), '-c:v', 'libx264', '-threads', str(args.threads),
               '-preset', 'slow', '-crf', '17', '-r', str(fps), '-fps_mode', 'cfr',
               '-video_track_timescale', str(fps*1000), '-color_primaries', 'bt709',
               '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
               '-movflags', '+faststart', str(stage)]
    started = time.monotonic()
    with (qa/(output.stem+'.encode.log')).open('w') as log:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=log)
        try:
            for frame in range(1, count+1):
                process.stdin.write(source.get(frame, args.variant).tobytes())
                if frame % (fps*5) == 0 or frame == count:
                    print(json.dumps({'frame': frame, 'total': count, 'elapsed_seconds': round(time.monotonic()-started, 2)}), flush=True)
            process.stdin.close()
            if process.wait() != 0:
                raise RuntimeError('FFmpeg encoding failed; inspect the job encode log')
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait()
    if audio_path:
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                        '-i', str(stage), '-i', str(audio_path), '-map', '0:v:0', '-map', '1:a:0',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                        '-movflags', '+faststart', str(output)], check=True)
    else:
        shutil.copyfile(stage, output)
    report = verify(job, output, qa/(output.stem+'.verification.json'))
    stage.unlink()
    print(json.dumps({'file': str(output), 'passed': report['passed'], 'variant': args.variant,
                      'duration_seconds': seconds, 'editorial_text_added_by_assembler': False,
                      'elapsed_seconds': round(time.monotonic()-started, 2)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    init = sub.add_parser('init')
    init.add_argument('directory')
    init.add_argument('--title', default='3D video')
    init.add_argument('--seconds', type=float, default=60)
    init.add_argument('--fps', type=int, default=30)
    init.add_argument('--width', type=int, default=1080)
    init.add_argument('--height', type=int, default=1920)
    enc = sub.add_parser('assemble')
    enc.add_argument('job')
    enc.add_argument('--variant', choices=('clean', 'annotated'), default='clean')
    enc.add_argument('--output')
    enc.add_argument('--threads', type=int, default=3)
    enc.add_argument('--overwrite', action='store_true')
    check = sub.add_parser('verify')
    check.add_argument('job')
    check.add_argument('video')
    check.add_argument('--report', required=True)
    args = parser.parse_args()
    if args.action == 'init':
        init_job(args)
    elif args.action == 'assemble':
        assemble(args)
    else:
        result = verify(read_json(args.job), args.video, args.report)
        print(json.dumps({'passed': result['passed'], 'file': result['file']}))


if __name__ == '__main__':
    main()
