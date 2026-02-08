#!/usr/bin/python3

import requests
import argparse
import datetime
import json
import time
import sys
import os
from dotenv import load_dotenv

# TODO: Replace with path to log file
def log(content):
    with open("/path/to/cloudflare-dns.log", "a+") as f:    
        f.write(str(content) + "\n")      

# Environment variables passed in to auth hooks as per https://eff-certbot.readthedocs.io/en/stable/using.html#hooks
parser = argparse.ArgumentParser(
    prog="Certbot DNS Challenge",
    description="Manual Auth Hook for Porkbun DNS Challenge via Certbot"
)
parser.add_argument("option")
parser.add_argument("--certbot_domain", help="The domain being authenticated")
parser.add_argument("--certbot_validation", help="The validation string")
# parser.add_argument("certbot_token", help="Resource name part of the HTTP-01 challenge (HTTP-01 only)")
# parser.add_argument("certbot_remaining_challenges", help="Number of challenges remaining after the current challenges")
# parser.add_argument("certbot_all_domains", help="A comma-separated list of all domains challenged for the current certificate")

args = parser.parse_args()

option = args.option
subdomain = args.certbot_domain.split(".")[0]
domain = ".".join(args.certbot_domain.split(".")[1:])

load_dotenv()

ZONE_ID = os.environ["ZONE_ID"]
ZONE_NAME = os.environ["ZONE_NAME"]
API_ROOT = f"https://api.cloudflare.com/client/v4/zones/{ZONE_ID}"

headers = {
    "Authorization": "Bearer " + os.environ["CLOUDFLARE_API_KEY"],
}

domain_name = f"_acme-challenge.{subdomain}.{ZONE_NAME}" 
domain_type = "TXT"
domain_content = args.certbot_validation
data = {
    "name": domain_name,
    "ttl": 3600,
    "type": domain_type,
    "comment": f"[{datetime.datetime.now()}] LetsEncrypt ACME Challenge",
    "content": domain_content,
    "proxied": False,
}

log(f"[{datetime.datetime.now()}] - cloudflare-dns.py called")

if option == "create":
    log(f"CREATE - Creating {domain_name}")
    r = requests.post(API_ROOT + "/dns_records", headers=headers, json=data)
    result = json.loads(r.content)

    if result["success"]:
        log("CREATE - Successfully created")
    else:
        log("CREATE - Creation failed")
        log(result)

elif option == "delete":
    log(f"DELETE - Deleting {domain_name}")
    r = requests.get(API_ROOT + "/dns_records", headers=headers)
    all_records = json.loads(r.content)
    acme_records = [record for record in all_records["result"] if record["name"] == domain_name]

    for acme_record in acme_records:
        dns_record_id = acme_record["id"]
        r = requests.get(API_ROOT + f"/dns_records/{dns_record_id}", headers=headers)
        result = json.loads(r.content)
        if not result["success"]:
            log("DELETE - Doing nothing as the record does not exist")

        dr = requests.delete(API_ROOT + f"/dns_records/{dns_record_id}", headers=headers)
        result = json.loads(r.content)
        if result["success"]:
            log("DELETE - Successfully deleted")
        else:
            log("DELETE - Deletion failed")
            log(result)

else:
    log(f"option {option} is not supported")
    exit(1)

