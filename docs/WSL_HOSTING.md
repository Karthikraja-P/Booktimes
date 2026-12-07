# Host Booktimes on the VastraX WSL machine

The hosting Compose file starts only the Booktimes Next.js frontend. It uses the existing Booktimes AWS API for accounts, storage, and administration. Use a separate Compose project so its container and lifecycle are independent of VastraX and the local Booktimes development stack.

## Start the frontend

From the Booktimes checkout on the WSL host, confirm the existing tunnel container is running and find the network used by its VastraX route.

```bash
docker inspect --format '{{range $name, $_ := .NetworkSettings.Networks}}{{println $name}}{{end}}' vastrax-tunnel
```

If the command lists multiple networks, use the one shared with the VastraX frontend. Use the Booktimes stack's current `ApiBaseUrl` output, without a trailing slash.

```bash
export BOOKTIMES_TUNNEL_NETWORK='<network from docker inspect>'
export BOOKTIMES_API_URL='https://rndywb4bha.execute-api.ap-south-1.amazonaws.com'
docker compose -p booktimes-hosted -f compose.hosting.yaml up -d --build
curl -fsS http://127.0.0.1:3001/api/health
```

The hosted container uses host port 3001. Stop the old Booktimes frontend first if it occupies that port. Changing the API URL requires rebuilding because Next.js writes the rewrite during the build. To publish code updates, fast-forward the checkout from GitHub and run the same Compose command again.

## Enable the public origin

Deploy the existing Booktimes AWS stack with `AppOrigin=https://booktimes.in` and `SecureCookies=true`. The existing [PowerShell deployment script](../scripts/deploy-aws.ps1) sets secure cookies when passed the HTTPS origin through `-AppOrigin`. Preserve the stack's current storage parameters. The AWS backend accepts one exact browser origin, so use the HTTPS hostname for account and admin testing once this is set.

Add `booktimes.in` as a separate Cloudflare zone, review any existing DNS records, and set the nameservers assigned by Cloudflare at GoDaddy. Once the zone is active, use the existing Cloudflare Tunnel to add a published application route for `booktimes.in` to `http://booktimes-web:3000`. The service name resolves from the tunnel container on the shared Docker network. Use the new hostname in its own route.

Verify `/stories`, all four PDF previews, `/api/health`, test-account sign-in and `/admin` over HTTPS. The PC, WSL, Docker and tunnel must stay running for the public site to remain available.
