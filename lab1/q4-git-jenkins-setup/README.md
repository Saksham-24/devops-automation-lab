# Lab 1 — Question 4: Installing and Configuring Git & Jenkins on Ubuntu Linux

## Files
- [`setup.sh`](./setup.sh) — Installs Git, OpenJDK 17 LTS, configures global Git settings (`init.defaultBranch main`), imports the official Jenkins keyring into `/usr/share/keyrings/jenkins-keyring.asc`, and enables the `jenkins` systemd service.

## Verification Checklist

| Component | Audit Command | Expected Result |
|---|---|---|
| Git Binary | `git --version` | `git version 2.x` |
| Git Identity | `git config user.name` / `user.email` | Configured globally |
| Java Runtime | `java -version` | OpenJDK 17 LTS |
| Jenkins Daemon | `systemctl is-active jenkins` | `active` |
| Initial Admin Unlock | `sudo cat /var/lib/jenkins/secrets/initialAdminPassword` | Prints initial setup password for `:8080` |
