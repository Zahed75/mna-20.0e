FROM python:3.12-slim-bookworm

ARG ODOO_UID=1000
ENV ODOO_HOME=/opt/odoo \
    ODOO_DATA=/var/lib/odoo \
    DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        curl \
        libffi-dev \
        libjpeg62-turbo-dev \
        libldap2-dev \
        libpng-dev \
        libpq-dev \
        libsasl2-dev \
        libssl-dev \
        libxml2-dev \
        libxslt1-dev \
        postgresql-client \
        fonts-noto-core \
        fonts-noto-ui-core \
        wkhtmltopdf \
        zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Odoo needs the patched wkhtmltopdf build: the distro package silently drops
# PDF headers/footers (logo, company address, report footer).
RUN curl -sSL -o /tmp/wkhtmltox.deb https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-3/wkhtmltox_0.12.6.1-3.bookworm_amd64.deb \
    && apt-get update && apt-get install -y --no-install-recommends /tmp/wkhtmltox.deb \
    && rm -rf /var/lib/apt/lists/* /tmp/wkhtmltox.deb

# Create the odoo user BEFORE copying the source tree, so ownership can be
# applied by COPY --chown below. A `chown -R` over the ~2.2 GB source tree
# takes 15+ minutes on slow disks — this is what made builds hang.
RUN useradd --create-home --home-dir $ODOO_DATA --uid ${ODOO_UID} --shell /bin/bash odoo \
    && mkdir -p $ODOO_DATA /etc/odoo \
    && chown -R odoo:odoo $ODOO_DATA /etc/odoo

# Standalone launcher: in prefork mode Odoo re-execs sys.argv[0] to spawn the
# gevent/websocket worker, which breaks when started via `python3 -m odoo`
# (odoo/__main__.py run as a script fails its relative imports). A plain
# script keeps re-exec working.
RUN printf '#!/usr/bin/env python3\nimport sys; sys.path.insert(0, "/opt/odoo")\nimport odoo.cli\nodoo.cli.main()\n' > /usr/local/bin/odoo-server \
    && chmod +x /usr/local/bin/odoo-server

WORKDIR $ODOO_HOME

# Install Python deps first so this layer is cached unless requirements change
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Odoo source and custom addons (with ownership set inline)
COPY --chown=odoo:odoo . .

# Remove study-only module that blocks Odoo publisher warranty pings.
# A licensed production instance must phone home; keeping this module would
# eventually cause the database to be blocked by Odoo.
RUN rm -rf /opt/odoo/custom_addons/db_expiry_guard

# The real production config is mounted at runtime from ./config/odoo.conf.
# Do not bake secrets into the image. Use a small entrypoint to fail fast
# if the operator forgot to mount the config file.
COPY --chown=odoo:odoo scripts/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

USER odoo
VOLUME ["$ODOO_DATA"]
EXPOSE 8069 8072

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["odoo-server", "-c", "/etc/odoo/odoo.conf"]
