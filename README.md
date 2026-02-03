# 🏴‍☠️ Pwn Board - SSH Access Monitor

A dockerized red team dashboard that monitors SSH access across multiple machines by testing default passwords. Provides real-time visibility into which machines are still using default credentials.

## Features

- **Real-time monitoring** of SSH access across multiple machines
- **Color-coded table** showing access status:
  - 🟢 **Green (PWNED)**: Default password still works - machine is accessible
  - 🔴 **Red (SECURED)**: Password has been changed - access denied
  - 🟠 **Orange (ERROR)**: Connection error or machine unreachable
- **Auto-refresh** checks every 60 seconds
- **Configurable** users and machines via JSON
- **Web-based interface** accessible from any browser
- **Statistics dashboard** showing overall security posture

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Network access to target machines

### Build and Run

1. **Clone or extract to a directory:**
```bash
cd pwn-board
```

2. **Edit config.json** to match your environment (see Configuration section)

3. **Build and run with Docker Compose:**
```bash
docker-compose up --build
```

4. **Access the dashboard:**
```
http://localhost:5000
```

### Alternative: Run with Docker only
```bash
# Build
docker build -t pwn-board .

# Run (using host network for local machine access)
docker run -d \
  --name pwn-board \
  --network host \
  -v $(pwd)/config.json:/app/config.json:ro \
  pwn-board
```

## Configuration

Edit `config.json` to configure users and machines:

```json
{
  "users": [
    {
      "username": "admin",
      "full_name": "Administrator",
      "group": "Admins",
      "password": "DefaultPass123!",
      "admin": true
    }
  ],
  "machines": [
    {
      "name": "web-server",
      "ip": "10.1.1.10"
    }
  ]
}
```

### User Fields:
- `username`: SSH login username
- `full_name`: Display name (shown in table)
- `group`: User group/role (for organization)
- `password`: Default password to test
- `admin`: Boolean flag (shows ADMIN badge)

### Machine Fields:
- `name`: Machine identifier (shown in table header)
- `ip`: IP address or hostname

### Applying Configuration Changes

The config file is mounted as a volume, so you can edit it without rebuilding:

1. Edit `config.json`
2. Restart the container:
```bash
docker-compose restart
```

Or just wait for the next auto-refresh cycle (60 seconds).

## How It Works

1. **Periodic Checks**: Every 60 seconds, the app attempts SSH login to each machine using the configured default passwords
2. **Status Tracking**: Results are stored and displayed in the web interface:
   - **Success (Green)**: SSH authentication succeeded = default password still active
   - **Failed (Red)**: SSH authentication failed = password has been changed
   - **Error (Orange)**: Connection timeout/error = machine unreachable or SSH not available
3. **Real-time Updates**: The web interface polls for updates every 10 seconds

## Security Considerations

⚠️ **WARNING**: This tool is designed for authorized red team exercises and security assessments only.

- Store config files securely (contains passwords)
- Use only on networks you have permission to test
- Consider using read-only volume mounts for config
- The tool does not perform any exploitation, only authentication checks
- No data is exfiltrated or modified on target systems

## Troubleshooting

### Can't connect to machines
- Verify Docker is using host network mode
- Check firewall rules
- Ensure target machines allow SSH connections
- Verify IP addresses in config.json

### Container won't start
```bash
# Check logs
docker-compose logs

# Or for standalone Docker
docker logs pwn-board
```

### Changes to config.json not reflected
```bash
# Restart the container
docker-compose restart
```

## Customization

### Change check interval
Edit `app.py` line with `background_checker(60)` - change 60 to desired seconds

### Change web interface refresh rate
Edit `templates/index.html` - find `setInterval(fetchStatus, 10000)` - change 10000 to desired milliseconds

### Change port
Edit `docker-compose.yml` - change `"5000:5000"` to `"YOUR_PORT:5000"`

## Architecture

```
┌─────────────────┐
│   Web Browser   │
│  (Dashboard UI) │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│  Flask Web App  │
│   (app.py)      │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌────────┐
│Config  │ │ SSH    │
│Reader  │ │Checker │
└────────┘ └───┬────┘
              │ SSH
              ▼
       Target Machines
```

## Example Output

```
Username            | team-1-PoopDeck | team-1-SilkRoad | team-1-Courier
--------------------|-----------------|-----------------|----------------
AdmiralNelson ADMIN |   🔓 PWNED     |   🔒 SECURED   |  🔓 PWNED
quartermaster ADMIN |   🔓 PWNED     |   🔓 PWNED     |  ⚠️ ERROR
SaltyDog23          |   🔒 SECURED   |   🔒 SECURED   |  🔒 SECURED
```

## License

Use responsibly and only on systems you have authorization to test.

## Credits

Built for red team operations and security assessments.
