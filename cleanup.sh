#!/bin/bash

# CERTBOT_DOMAIN: The domain being authenticated
# CERTBOT_VALIDATION: The validation string
# CERTBOT_TOKEN: Resource name part of the HTTP-01 challenge (HTTP-01 only)
# CERTBOT_REMAINING_CHALLENGES: Number of challenges remaining after the current challenge
# CERTBOT_ALL_DOMAINS: A comma-separated list of all domains challenged for the current certificate

/usr/bin/python3 /path/to/cloudflare-dns.py delete --certbot_domain $CERTBOT_DOMAIN --certbot_validation $CERTBOT_VALIDATION

# Reload certificates
service apache2 restart
