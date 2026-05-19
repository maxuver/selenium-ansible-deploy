# Selenium standalone-chrome via Ansible + systemd

[![CI](https://github.com/maxuver/selenium-ansible-deploy/actions/workflows/ci.yml/badge.svg)](https://github.com/maxuver/selenium-ansible-deploy/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Idempotent Ansible role that runs a 24/7 [Selenium standalone-chrome](https://github.com/SeleniumHQ/docker-selenium)
on a dedicated host. **Managed by a systemd unit on top of `docker compose`** —
the standard pattern when you want a single long-lived stack with a clean
start/stop story.

## Architecture

```mermaid
flowchart LR
    AWX["AWX / Ansible CLI"] --> PB["playbook.yml"]
    PB --> DOCKER["tasks/docker.yml"]
    PB --> SEL["tasks/selenium.yml"]
    SEL --> COMPOSE["/opt/selenium/docker-compose.yml"]
    SEL --> UNIT["/etc/systemd/system/selenium.service"]
    UNIT -->|systemctl start| COMPOSE
    COMPOSE --> CONT["selenium-chrome container"]
    CONT --> HUB["WebDriver :4444"]
    CONT --> NOVNC["noVNC :7900"]
```

## Why `shm_size: 2g`

`/dev/shm` is too small in default container settings and Chrome crashes under
any meaningful parallelism. Bumping it to 2 GB is the classic fix — without it,
tests fail at random and the team blames flakiness.

## Why systemd + docker compose (not raw `docker run`)

- One file (`selenium.service`) ties container lifecycle to host lifecycle —
  `systemctl status selenium` is the single source of truth.
- After-reboot recovery is just `systemctl enable` — no Docker `restart` policies
  to argue with.
- Version upgrades = edit `selenium_image_tag` in defaults and rerun the play —
  the handler chain reloads systemd, re-creates the container.

## Variables

| Variable                        | Default              | Purpose                                          |
|---------------------------------|----------------------|--------------------------------------------------|
| `selenium_image`                | `selenium/standalone-chrome` | Container image.                         |
| `selenium_image_tag`            | `latest`             | Pin to e.g. `4.21.0` for reproducible tests.     |
| `selenium_se_node_max_sessions` | `1`                  | Parallel browser sessions per node.              |
| `selenium_shm_size`             | `2g`                 | /dev/shm size — keep at 2g+ to avoid crashes.    |
| `selenium_port_webdriver`       | `4444`               | WebDriver hub port.                              |
| `selenium_port_novnc`           | `7900`               | noVNC port for visual debugging.                 |

## Usage

```bash
ansible-galaxy collection install -r ansible/requirements.yml
cp ansible/inventory/hosts.ini.example ansible/inventory/hosts.ini
ansible-playbook -i ansible/inventory/hosts.ini ansible/playbook.yml
```

## Verification

```bash
curl -s http://<host>:4444/wd/hub/status | jq '.value.ready'   # → true
systemctl status selenium                                       # → active (exited)
```

## License

MIT — see [LICENSE](LICENSE).
