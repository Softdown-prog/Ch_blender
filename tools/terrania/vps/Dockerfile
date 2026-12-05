# Candidate standalone probe, not the City Horizon 4.2.3 worker.
FROM python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libegl1 libglib2.0-0 libgomp1 libx11-6 libxext6 libxi6 \
    libxrender1 libxfixes3 libxxf86vm1 libxkbcommon0 libxrandr2 libxcursor1 \
    libxinerama1 libsm6 libice6 coreutils \
    && rm -rf /var/lib/apt/lists/*
RUN python -m pip download --only-binary=:all: --no-deps --dest /tmp/wheels bpy==5.3.0 \
    && cd /tmp/wheels \
    && echo '5850cd39369e4cd8c67ed067d39ec1e57426103ddc709436e13209b56665c6a0  bpy-5.3.0-cp313-cp313-manylinux_2_28_x86_64.whl' | sha256sum -c - \
    && python -m pip install --no-cache-dir --only-binary=:all: ./bpy-5.3.0-cp313-cp313-manylinux_2_28_x86_64.whl pillow \
    && python -m pip check \
    && rm -rf /tmp/wheels
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
WORKDIR /opt/ch-probe
COPY smoke.py .
USER 61110:61110
ENTRYPOINT ["timeout", "--kill-after=15s", "600s", "python", "-u", "/opt/ch-probe/smoke.py"]
