FROM python:3.12

# Maintainer and author
LABEL maintainer="Nathan Gaddis <ngaddis@rti.org>"
LABEL description="GWASLab - Python toolkit for handling GWAS summary statistics"
LABEL software-website="https://cloufield.github.io/gwaslab/"
LABEL software-version="4.2.2"

# Install system dependencies, build tools needed for compilation (e.g. C/C++ extensions),
# and fonts for plotting
RUN apt update && apt install -y --no-install-recommends \
    build-essential \
    bcftools \
    ca-certificates \
    cabextract \
    gzip \
    libfontenc1 \
    libmspack0 \
    procps \
    tabix \
    wget \
    xfonts-encodings \
    xfonts-utils \
    && wget http://ftp.de.debian.org/debian/pool/contrib/m/msttcorefonts/ttf-mscorefonts-installer_3.8_all.deb \
    && dpkg -i ttf-mscorefonts-installer_3.8_all.deb \
    && rm ttf-mscorefonts-installer_3.8_all.deb \
    && fc-cache -f -v \
    && pip install --upgrade pip \
    && python -m pip install --no-cache-dir "tables" \
    && python -m pip install --no-cache-dir "gwaslab==4.2.2" \
    && python -m pip install --upgrade "numpy>=2.0" \
    && python -m pip install --no-cache-dir notebook \
    && python -m pip install --no-cache-dir "pysam" \
    && python -m pip install --no-cache-dir "weasyprint" \
    && apt purge -y --auto-remove build-essential \
    && rm -rf /var/lib/apt/lists/*

# Add plotting, sumstats, reference, and io CLI wrappers
RUN mkdir -p /opt/common
ADD common/gwaslab_*.py /opt/common/
RUN mkdir -p /opt/plot
ADD plot/gwaslab_plot_*.py /opt/plot/
RUN mkdir -p /opt/reference
ADD reference/gwaslab_*.py /opt/reference/
RUN mkdir -p /opt/sumstats/{core,fix,filter,downstream}
ADD sumstats/core/gwaslab_sumstats_*.py /opt/sumstats/core/
ADD sumstats/fix/gwaslab_sumstats_*.py /opt/sumstats/fix/
ADD sumstats/filter/gwaslab_sumstats_*.py /opt/sumstats/filter/
ADD sumstats/downstream/gwaslab_sumstats_*.py /opt/sumstats/downstream/
RUN mkdir -p /opt/workflows
ADD workflows/gwaslab*.py /opt/workflows/
RUN chmod -R 755 /opt/
ENV PATH="/opt:/opt/common:/opt/plot:/opt/reference:/opt/sumstats/core:/opt/sumstats/fix:/opt/sumstats/filter:/opt/sumstats/downstream:/opt/workflows:${PATH}"

# Set working directory
RUN mkdir -p /data/{inputs,templates}
WORKDIR /data
ADD inputs/formatbook.json /data/inputs/
ADD templates/ /data/templates/
RUN chmod -R 777 /data
ENV GWASLAB_DATA_DIR="/data"
ENV GWASLAB_CONFIG="/data/config.json"
ENV MPLCONFIGDIR="/data"
ENV XDG_CACHE_HOME=/data/.cache

# Default command
CMD ["python3", "-c", "import gwaslab as gl; print(f'GWASLab version: {gl.__version__}')"]

