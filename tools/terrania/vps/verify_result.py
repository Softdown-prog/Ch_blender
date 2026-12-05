"""Reject incomplete or unsuccessful capacity probes, even if a log contains PASS."""
import argparse
import json
import math
import re
from pathlib import Path

LIMIT_BYTES = 1536 * 1024 * 1024


def verify(log, state):
    if state.get('ExitCode') != 0 or state.get('OOMKilled') is not False or state.get('Status') != 'exited':
        raise ValueError('Container did not exit cleanly')
    records = [line.split('CH_SMOKE_RESULT ', 1)[1] for line in log.splitlines() if 'CH_SMOKE_RESULT ' in line]
    if len(records) != 1:
        raise ValueError('Expected exactly one smoke report')
    result = json.loads(records[0])
    expected = {'contract': 'CH_TERRANIA_VPS_SMOKE_V1', 'status': 'pass', 'device': 'CPU',
                'denoiser': 'OPENIMAGEDENOISE', 'threads': 2, 'samples': 8,
                'resolution': [480, 480], 'promotion': 'candidate-not-approved'}
    if any(result.get(k) != v for k, v in expected.items()) or not str(result.get('blender', '')).startswith('5.3.0'):
        raise ValueError('Unexpected smoke report')
    for key in ('seconds', 'processPeakRSSMiB'):
        n = result.get(key)
        if type(n) not in (int, float) or not math.isfinite(n) or n <= 0:
            raise ValueError('Invalid metric: ' + key)
    if result['processPeakRSSMiB'] > 1536 or result['seconds'] > 615:
        raise ValueError('Probe exceeded resource envelope')
    peak = result.get('cgroupPeakBytes')
    if type(peak) is not int or not 0 < peak <= LIMIT_BYTES:
        raise ValueError('Missing or excessive cgroup peak (cgroup v2 required)')
    if not re.fullmatch(r'[a-f0-9]{64}', str(result.get('pngSha256', ''))):
        raise ValueError('Missing PNG digest')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('state', type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.log.read_text(), json.loads(args.state.read_text())), indent=2))


if __name__ == '__main__':
    main()
