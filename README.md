A set of scripts used to automate renewal of Lets Encrypt certificates used by Apache web server

Sample usage:

```bash
/usr/bin/certbot certonly --manual --preferred-challenges=dns --manual-auth-hook /path/to/authenticator.sh --manual-cleanup-hook /path/to/cleanup.sh -d example.com
```
