# Pinned external feature reconstruction

The source commit is recorded in pinned_commit.json. AfterImage.py, netStat.py,
FeatureExtractor.py and LICENSE were downloaded from ymirsky/Kitsune-py at that commit.
They are reference material; the stock 100-feature netStat is not used as a 115-feature
extractor. LICENSE is retained. AfterImage.py numerical primitives are used by the
project adapter tools/check_external_feature_fixture.py.

The adapter restores the H scalar group, uses directional channel/socket-pair keys,
distinguishes scalar variance from paired standard deviation, orders magnitude/radius
according to the archived 115-column contract, retains the original (not truncated)
frame length, and reproduces zero-initialized jitter. NumPy's removed np.Inf alias is
provided locally for compatibility, with no estimator changes.

The original author's OS Scan PCAP archive acquisition is pinned in pcap_download.json.
The first 1,000 packets were used to diagnose the mapping; the next 20,000 were a held-out
fixture. All 115 values per packet passed rtol=1e-5, atol=1e-5 against archived values.
Large absolute jitter residuals can coexist with small relative error because the legacy
zero-origin first interval includes epoch-scale time. This is disclosed rather than
silently replaced with a different feature definition.

Fixture validation does not establish correctness for every protocol or reproduce the
unavailable original N-BaIoT packet capture. It establishes the implemented numerical
contract against a public paired feature/packet reference. Header order follows the
accepted source feature manifest. No model score or target attack label was used to
choose the mapping.
