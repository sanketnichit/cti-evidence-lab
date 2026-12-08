# Linux rerun

Use a disposable Linux x86-64 VM or container with CPU access, Python 3.7.17, Git, curl, unzip and a C/C++ build toolchain. Keep the legacy environment and external checkout outside the tracked project. The setup below is a candidate reconstruction. The Windows attempt needed both these spaCy compatibility pins and retries or byte-range recovery for large dependency downloads. The assembled Linux environment and historical model combination still need validation.

From the CTI Evidence Lab repository, set a separate output directory and clone the pinned source.

```bash
set -eu
lab="$PWD"
study="$lab/research/experiments/external_software_reproduction_v0.1"
work="$(mktemp -d)"
git clone https://github.com/ksatvat/EXTRACTOR.git "$work/EXTRACTOR"
git -C "$work/EXTRACTOR" checkout --detach f868ce1cee1f9f2b3d4fde34bfdc2c6b0080e438
git -C "$work/EXTRACTOR" ls-tree -r HEAD > "$work/extractor-tree.txt"
python3.7 -m venv "$work/venv"
legacy="$work/venv/bin/python"
"$legacy" -VV > "$work/python-version.txt"
"$legacy" -m pip install 'pip==24.0' 'setuptools==68.0.0' 'wheel==0.42.0'
"$legacy" -m pip --log "$work/pip-install.log" install \
  --extra-index-url https://download.pytorch.org/whl/cpu 'torch==1.13.1+cpu'
sed -E '/^[Pp]attern[[:space:]]*==/d' "$work/EXTRACTOR/requirements.txt" > "$work/requirements.txt"
cat > "$work/constraints.txt" <<'EOF'
murmurhash==1.0.2
cymem==2.0.2
preshed==2.0.1
thinc==7.0.8
blis==0.2.4
overrides==1.9
scikit-learn==0.21.3
EOF
"$legacy" -m pip --log "$work/pip-install.log" install --timeout 45 \
  -c "$work/constraints.txt" -r "$work/requirements.txt"
"$legacy" -m pip freeze --all > "$work/python-freeze.txt"
```

The EXTRACTOR tree supplies the `pattern` directory with version 3.6. The runner imports from that checkout. If the legacy resolver still fails, preserve its log before changing pins and record the new environment as a separate condition. The compatibility pins restored the AllenNLP predictor import with PyTorch 1.13.1+cpu on Windows. The Linux PyTorch wheel and full NLP models still need validation. Use CPU packages. Freeze and hash any substituted dependencies. A licensed binary or checkpoint should retain the upstream terms.

Obtain the public model assets. The spaCy version below is compatible with the upstream spaCy pin. The original spaCy model build and CRUcialG's comparator configuration remain unverified. The SRL model download matches the URL in the EXTRACTOR code comment and is saved at the filename the code expects. Downloading both archives requires about 1.56 GB.

```bash
curl -fL --retry 2 'https://arxiv.org/html/2410.11209v1' -o "$work/crucialg-v1.html"
curl -fL --retry 2 'https://s3-us-west-2.amazonaws.com/allennlp/models/srl-model-2018.05.25.tar.gz' \
  -o "$work/EXTRACTOR/srl-model.tar.gz"
curl -fL --retry 2 'https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-2.1.0/en_core_web_lg-2.1.0.tar.gz' \
  -o "$work/en_core_web_lg-2.1.0.tar.gz"
"$legacy" -m pip --log "$work/pip-install.log" install --no-deps "$work/en_core_web_lg-2.1.0.tar.gz"
nltk_revision=550b6625bcef1f2abff2ff770a5a0d272c9c6b2a
nltk_base="https://raw.githubusercontent.com/nltk/nltk_data/$nltk_revision/packages"
export NLTK_DATA="$work/nltk_data"
mkdir -p "$NLTK_DATA/tokenizers" "$NLTK_DATA/corpora"
curl -fL "$nltk_base/tokenizers/punkt.zip" -o "$work/punkt.zip"
curl -fL "$nltk_base/corpora/wordnet.zip" -o "$work/wordnet.zip"
curl -fL "$nltk_base/corpora/wordnet_ic.zip" -o "$work/wordnet_ic.zip"
curl -fL "$nltk_base/corpora/sentiwordnet.zip" -o "$work/sentiwordnet.zip"
sha256sum "$work/EXTRACTOR/srl-model.tar.gz" "$work/en_core_web_lg-2.1.0.tar.gz" \
  "$work/punkt.zip" "$work/wordnet.zip" "$work/wordnet_ic.zip" \
  "$work/sentiwordnet.zip" "$work/crucialg-v1.html" > "$work/input-checksums.txt"
cat > "$work/nltk-checksums.txt" <<'EOF'
51c3078994aeaf650bfc8e028be4fb42b4a0d177d41c012b6a983979653660ec  punkt.zip
cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59  wordnet.zip
a931b34bb9013ac3c1291f64c812fd039802995a2b1246b8f7525e82080110e3  wordnet_ic.zip
b66876a17aaeb4c7c7c8d2f5bb2cf91fde16e1b76e2421e5480fedd17ad248c1  sentiwordnet.zip
EOF
(cd "$work" && sha256sum -c nltk-checksums.txt)
unzip -q "$work/punkt.zip" -d "$NLTK_DATA/tokenizers"
for corpus in wordnet wordnet_ic sentiwordnet; do
  unzip -q "$work/$corpus.zip" -d "$NLTK_DATA/corpora"
done
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1
"$legacy" -m pip freeze --all > "$work/python-freeze.txt"
"$legacy" -c 'import spacy, neuralcoref; spacy.load("en_core_web_lg")' \
  > "$work/model-import.log" 2>&1
```

If the import retrieves a neuralcoreference model, record its cache inventory and hashes separately. Preserve failures in this preflight. Once the assets are available, run the two public text inputs with networking disabled. Execute only the research tools; treat report text and indicators as inert input.

```bash
python3 "$study/run_extractor.py" --checkout "$work/EXTRACTOR" \
  --appendix-html "$work/crucialg-v1.html" --output "$work/matrix" \
  --python "$legacy"
"$legacy" "$study/probe_extractor.py" "$work/EXTRACTOR" "$work/component-probe"
```

The matrix uses UTF-8, disables bytecode writes to the pinned checkout and logs all eight cells. It returns nonzero if any cell fails or emits no DOT. Its only runtime shim sends Graphviz's viewer call to the original DOT save method. Raw DOT may include an absolute output path in its graph name. Retain the raw hash and compare content by graph properties as specified in the protocol. Use a fresh output directory on retry.

Replay the verified ChronoCTI publication graph audit with Python 3.11 or later. This command reads only GEXF text in the ZIP.

```bash
curl -fL --retry 2 https://ndownloader.figshare.com/files/47065648 -o "$work/ChronoCTI-v3.zip"
sha256sum "$work/ChronoCTI-v3.zip"
python3 "$study/audit_chronocti.py" "$work/ChronoCTI-v3.zip" "$work/chronocti-audit"
```

Figshare publishes MD5 `fc2b16d95933371b0918c33505987ec4`. The verified archive has SHA-256 `74ac4d12aa723887225b7815f90c8aae87d8ef1a43edbfd435ca8a54e9dc8237`. If a whole-file transfer stalls, fetch consistent byte ranges, concatenate in offset order, and verify both digests before opening it.
