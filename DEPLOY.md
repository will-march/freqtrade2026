# Deploy paper-trading bot to a free VM

Works on Oracle Cloud Always Free (recommended) or any Ubuntu VM.
Dry-run needs **no exchange API keys** — it uses public market data only.

## 1. Get the VM (Oracle Cloud)

1. Sign up at https://www.oracle.com/cloud/free/ (credit card needed for identity, not billed).
2. Create instance → shape **VM.Standard.A1.Flex** (2 OCPU / 12 GB, always free).
   If ARM is "out of capacity", retry another availability domain or use
   **VM.Standard.E2.1.Micro** (1 GB, also always free — enough for this bot).
3. OS: Ubuntu 24.04. Save the SSH key it gives you.
4. Networking: in the instance's Virtual Cloud Network → Security List, add an
   ingress rule for TCP port **8080** from your home IP only (FreqUI).

## 2. Install docker and the bot

```bash
ssh ubuntu@<VM_IP>
sudo apt update && sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker ubuntu && exit   # re-login for group to apply
```

Clone the project and create the server config (secrets are not in git):

```bash
git clone https://github.com/will-march/freqtrade2026.git
cd freqtrade2026
cp config-server.json.example config-server.json
# then edit config-server.json:
#   jwt_secret_key: output of `openssl rand -hex 32`
#   ws_token:       output of `openssl rand -hex 16`
#   password:       your FreqUI login password
```

## 3. Run it

```bash
cd ~/freqtrade2026
docker compose up -d
docker compose logs -f   # watch it start; Ctrl-C to stop watching
```

- FreqUI dashboard: `http://<VM_IP>:8080` — user `freqtrader`, password in
  `config-server.json`.
- On Ubuntu the VM firewall (iptables) may also block 8080:
  `sudo iptables -I INPUT -p tcp --dport 8080 -j ACCEPT` (then persist with
  `sudo apt install iptables-persistent`).
- Update to a newer freqtrade later: `docker compose pull && docker compose up -d`.

## 4. Judge the paper-trade after a few weeks

The strategy trades ~3-4 times/month per pair, so expect only a handful of
trades in a few weeks — judge behavior (entries match backtest signals, no
errors, funding fees applied), not profit. Compare against a backtest of the
same dates:

```bash
.venv/bin/freqtrade backtesting --config config.json \
  --strategy TSMomentumFutures --timerange 20260705-
```
