FROM python:3.7.17-bullseye@sha256:f36f6fe9ddb2622aab9803944cbe7e2bc50be75d624a081f7895e60e7c6b7f0a
ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 NLTK_DATA=/evidence/nltk_data \
    NEURALCOREF_CACHE=/evidence/neuralcoref-cache OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
RUN apt-get update && apt-get install -y --no-install-recommends git build-essential libgomp1 \
    && rm -rf /var/lib/apt/lists/*
RUN python -m pip install 'pip==24.0' 'setuptools==68.0.0' 'wheel==0.42.0' \
    && python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu 'torch==1.13.1+cpu'
RUN printf '%s\n' 'murmurhash==1.0.2' 'cymem==2.0.2' 'preshed==2.0.1' 'thinc==7.0.8' \
    'blis==0.2.4' 'overrides==1.9' 'scikit-learn==0.21.3' 'jsonnet==0.13.0' >/constraints.txt \
    && python -m pip install -c /constraints.txt 'nltk==3.4.5' 'spacy==2.1.0' 'allennlp==0.8.4' \
        'neuralcoref==4.0.0' 'graphviz==0.13.2' 'textblob==0.15.3' 'numpy==1.18.1' \
    && git config --system --add safe.directory /extractor
COPY en_core_web_lg-2.1.0.tar.gz en_core_web_sm-2.1.0.tar.gz /tmp/
RUN echo 'a260a236354a4cac47ff1260c84ee4cb980249f947753bb9bbb56b9bda678c7b  /tmp/en_core_web_lg-2.1.0.tar.gz' | sha256sum -c - \
    && echo '4db16860a8cdef56d436038ace6abeb9181a5176bdc8c16c755a20dced51e5f1  /tmp/en_core_web_sm-2.1.0.tar.gz' | sha256sum -c - \
    && python -m pip install --no-deps /tmp/en_core_web_lg-2.1.0.tar.gz /tmp/en_core_web_sm-2.1.0.tar.gz \
    && rm /tmp/en_core_web_lg-2.1.0.tar.gz /tmp/en_core_web_sm-2.1.0.tar.gz
