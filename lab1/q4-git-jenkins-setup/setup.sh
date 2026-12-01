#!/usr/bin/env bash
# Lab 1 Question 4: Install & configure Git and Jenkins on Ubuntu 22.04 LTS
set -euo pipefail

sudo apt update
sudo apt install -y git curl openjdk-17-jdk

git --version
java -version

# Configure global Git identity and default branch
git config --global user.name "Saksham Sehrawat"
git config --global user.email "saksham@example.com"
git config --global init.defaultBranch main
git config --global core.editor nano

# Add official Jenkins keyring and APT repository
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key | sudo tee \
    /usr/share/keyrings/jenkins-keyring.asc > /dev/null

echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | sudo tee \
    /etc/apt/sources.list.d/jenkins.list > /dev/null

sudo apt update
sudo apt install -y jenkins
sudo systemctl enable jenkins
sudo systemctl start jenkins
sudo systemctl status jenkins --no-pager
