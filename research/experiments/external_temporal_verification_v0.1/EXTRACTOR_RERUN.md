# Isolated EXTRACTOR rerun

Compatible candidate pair **spaCy 2.1.0 and en_core_web_lg 2.1.0**. The upstream requirements pin the library. The historical release metadata identifies the model version and dependency compatibility and publishes SHA-256 `a260a236354a4cac47ff1260c84ee4cb980249f947753bb9bbb56b9bda678c7b`. This identifies a compatible distribution. AllenNLP 0.8.4 also initializes its semantic-role predictor with `en_core_web_sm`. The offline recipe therefore stages the compatible small model at 2.1.0 as well. The exact model archive and configuration used for the published comparator figure remain unverified. [Explosion release](https://github.com/explosion/spacy-models/releases/tag/en_core_web_lg-2.1.0)

The Dockerfile is a Linux CPU recipe. The recovered model archives installed and passed preflight on Windows. The Docker recipe has no locally executed build with weights. Docker is absent locally and the WSL listing command fails with a missing-path error. Use the [previous Linux venv recipe](../external_software_reproduction_v0.1/LINUX_RERUN.md) if a local Python 3.7 interpreter is available.

Run from the project root on a Linux system with Docker, Git, curl and about 8 GB of free disk space. Work outside the project checkout. Keep downloaded third-party files local.

```bash
set -euo pipefail
lab="$PWD"
study="$lab/research/experiments/external_temporal_verification_v0.1"
work="$(mktemp -d)"
mkdir -p "$work/build" "$work/evidence/nltk_data/tokenizers" "$work/evidence/nltk_data/taggers" "$work/evidence/nltk_data/corpora" "$work/evidence/neuralcoref-cache" "$work/run"
git clone https://github.com/ksatvat/EXTRACTOR.git "$work/EXTRACTOR"
git -C "$work/EXTRACTOR" checkout --detach f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438

curl -fL --retry 3 -C - 'https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-2.1.0/en_core_web_lg-2.1.0.tar.gz' -o "$work/build/en_core_web_lg-2.1.0.tar.gz"
curl -fL --retry 3 -C - 'https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-2.1.0/en_core_web_sm-2.1.0.tar.gz' -o "$work/build/en_core_web_sm-2.1.0.tar.gz"
curl -fL --retry 3 -C - 'https://s3-us-west-2.amazonaws.com/allennlp/models/srl-model-2018.05.25.tar.gz' -o "$work/EXTRACTOR/srl-model.tar.gz"
curl -fL --retry 3 'https://s3.amazonaws.com/models.huggingface.co/neuralcoref/neuralcoref.tar.gz' -o "$work/neuralcoref.tar.gz"
curl -fL --retry 3 'https://arxiv.org/html/2410.11209v1' -o "$work/evidence/crucialg-v1.html"
sha256sum "$work/build/en_core_web_lg-2.1.0.tar.gz" "$work/build/en_core_web_sm-2.1.0.tar.gz" "$work/EXTRACTOR/srl-model.tar.gz" "$work/neuralcoref.tar.gz" "$work/evidence/crucialg-v1.html" > "$work/asset-sha256.txt"

data=https://raw.githubusercontent.com/nltk/nltk_data/550b6625bcef1f2abff2ff770a5a0d272c9c6b2a/packages
curl -fL "$data/tokenizers/punkt.zip" -o "$work/punkt.zip"
curl -fL "$data/taggers/averaged_perceptron_tagger.zip" -o "$work/averaged_perceptron_tagger.zip"
for name in wordnet wordnet_ic sentiwordnet; do curl -fL "$data/corpora/$name.zip" -o "$work/$name.zip"; done
(cd "$work" && sha256sum -c <<'SUMS'
51c3078994aeaf650bfc8e028be4fb42b4a0d177d41c012b6a983979653660ec  punkt.zip
cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59  wordnet.zip
a931b34bb9013ac3c1291f64c812fd039802995a2b1246b8f7525e82080110e3  wordnet_ic.zip
b66876a17aaeb4c7c7c8d2f5bb2cf91fde16e1b76e2421e5480fedd17ad248c1  sentiwordnet.zip
e1f13cf2532daadfd6f3bc481a49859f0b8ea6432ccdcd83e6a49a5f19008de9  averaged_perceptron_tagger.zip
SUMS
)
unzip -q "$work/punkt.zip" -d "$work/evidence/nltk_data/tokenizers"
unzip -q "$work/averaged_perceptron_tagger.zip" -d "$work/evidence/nltk_data/taggers"
for name in wordnet wordnet_ic sentiwordnet; do unzip -q "$work/$name.zip" -d "$work/evidence/nltk_data/corpora"; done
tar -tzf "$work/neuralcoref.tar.gz" > "$work/neuralcoref-files.txt"
tar --no-same-owner -xzf "$work/neuralcoref.tar.gz" -C "$work/evidence/neuralcoref-cache"
test -f "$work/evidence/neuralcoref-cache/neuralcoref/cfg"

docker build --platform linux/amd64 -f "$study/Dockerfile" -t cti-extractor-legacy "$work/build" 2>&1 | tee "$work/build.log"
docker image inspect cti-extractor-legacy --format '{{.Id}}' > "$work/image-id.txt"
docker run --rm --network none cti-extractor-legacy python -m pip freeze --all > "$work/freeze.txt"
docker run --rm --network none --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  --mount "type=bind,src=$lab,dst=/lab,readonly" \
  --mount "type=bind,src=$work/EXTRACTOR,dst=/extractor,readonly" \
  --mount "type=bind,src=$work/evidence,dst=/evidence,readonly" \
  --mount "type=bind,src=$work/run,dst=/run-results" \
  cti-extractor-legacy python /lab/research/experiments/external_software_reproduction_v0.1/run_extractor.py \
    --checkout /extractor --appendix-html /evidence/crucialg-v1.html --output /run-results/matrix \
    --python /usr/local/bin/python --timeout 1800
```

Review the archive listing for the expected public model files before extraction. The two historical weights outside the Explosion release have no publisher checksum verified here. The study assembled them from their public endpoints and verified gzip integrity. The observed SHA-256 values were `84209ace5bef6497b215c6e2a3cbc69dd57944fbadb3cac1ed891f58c74190a2` for SRL and `e6140dc57e67e6f2978f21a645457066b1bb66b64f5b1f4949b1ffc7342e699d` for neuralcoreference. Retain your retrieved hashes and source URLs. If a transfer fails, retain the partial file and retry the same URL with `curl -C -`. Verify the Explosion digest before installation. Capture the base-image digest if repeating on another machine. The matrix runs the pinned Python code with a headless DOT-save shim and no bytecode writes. Appendix B is a rendered-text reconstruction. A successful run on it would remain distinct from an exact replication of CRUcialG Figure 1A.
