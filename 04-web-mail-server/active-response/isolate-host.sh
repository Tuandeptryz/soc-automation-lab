#!/bin/bash
LOG=/var/ossec/logs/active-responses.log
MGR=192.168.20.128
read INPUT
CMD=$(echo "$INPUT" | jq -r .command)

if [ "$CMD" = "add" ]; then
  # Che do bao tri: dang khoi phuc thi khong co lap
  if [ -f /run/soc-maintenance ]; then
    echo "$(date) isolate-host: SKIPPED (maintenance)" >> $LOG
    exit 0
  fi
  # Bat tay voi Wazuh: dang ky khoa 'isolate-host'
  echo '{"version":1,"origin":{"name":"isolate-host","module":"active-response"},"command":"check_keys","parameters":{"keys":["isolate-host"]}}'
  read RESP
  if [ "$(echo "$RESP" | jq -r .command)" != "continue" ]; then
    echo "$(date) isolate-host: ALREADY ISOLATED, skip" >> $LOG
    exit 0
  fi
  iptables -I OUTPUT 1 -d $MGR -j ACCEPT
  iptables -I INPUT 1 -s $MGR -j ACCEPT
  iptables -A INPUT -j DROP
  iptables -A OUTPUT -j DROP
  echo "$(date) isolate-host: HOST ISOLATED" >> $LOG

elif [ "$CMD" = "delete" ]; then
  iptables -F
  echo "$(date) isolate-host: HOST RELEASED" >> $LOG
fi
