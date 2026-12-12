#!/usr/bin/env python3
"""Serialize with GitHub's legacy branch publisher until Pages uses Actions."""
import json
import os
import time
from urllib.request import Request, urlopen


def pending_legacy_runs(runs, sha):
    return [run for run in runs if run['head_sha'] == sha
            and run['name'] == 'pages build and deployment'
            and run['status'] != 'completed']


def main():
    repo = os.environ['GITHUB_REPOSITORY']
    sha = os.environ['GITHUB_SHA']
    token = os.environ['GH_TOKEN']
    endpoint = f'https://api.github.com/repos/{repo}/actions/runs?head_sha={sha}&per_page=100'
    for attempt in range(36):
        request = Request(endpoint, headers={'Authorization':'Bearer '+token,
                          'Accept':'application/vnd.github+json', 'X-GitHub-Api-Version':'2022-11-28'})
        with urlopen(request, timeout=20) as response:
            runs = json.load(response)['workflow_runs']
        pending = pending_legacy_runs(runs, sha)
        if not pending:
            print('No pending legacy branch publication; deploying the built artifact.')
            return
        print(f'Waiting for {len(pending)} legacy publication run(s) before the final artifact deployment.', flush=True)
        time.sleep(10)
    raise SystemExit('Legacy Pages publication did not finish within six minutes; no competing deployment was started.')


if __name__ == '__main__':
    main()
