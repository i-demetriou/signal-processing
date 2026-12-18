# captures/

IQ recordings go here. They're git-ignored (they're large). Keep the
`.sigmf-meta` sidecar next to each `.sigmf-data` so the sample rate and
centre frequency aren't lost.

```bash
python -m sdrlab capture --backend uhd --freq 1090e6 --rate 2e6 --seconds 10 -o captures/adsb
inspectrum captures/adsb.sigmf-data
```
