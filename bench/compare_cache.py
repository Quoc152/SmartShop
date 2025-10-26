"""Simple benchmark script to compare product list latency before/after cache.

Usage:
    python bench/compare_cache.py --url http://localhost:8000/api/products/?page=1 --requests 100

Note: run the web server (docker-compose or manage.py runserver) before using.
"""
import time
import argparse
import requests

def run(url, n):
    times = []
    for i in range(n):
        t0 = time.time()
        r = requests.get(url)
        t1 = time.time()
        times.append((t1 - t0) * 1000)
        if r.status_code != 200:
            print('non-200', r.status_code)
    return times

def summarize(times):
    if not times:
        return {}
    import statistics
    return {
        'count': len(times),
        'min_ms': min(times),
        'max_ms': max(times),
        'mean_ms': statistics.mean(times),
        'median_ms': statistics.median(times),
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', required=True)
    parser.add_argument('--requests', type=int, default=50)
    args = parser.parse_args()

    print('Running', args.requests, 'requests to', args.url)
    times = run(args.url, args.requests)
    print('Summary:', summarize(times))

if __name__ == '__main__':
    main()
