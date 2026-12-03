#!/bin/bash
set +e
echo "=== /root/.cache ==="; ls -la /root/.cache 2>&1 | head -20
echo "=== routebtool ==="; ls -la /root/.cache/routeb-protocol-tools 2>&1 | head -20
echo "=== verilator bins ==="; ls /usr/local/bin/verilator 2>&1; ls -d /opt/* 2>&1 | head
echo "=== litex ==="; python3 -c "import litex, migen; print('litex ok')" 2>&1 | tail -3
echo "=== home ==="; ls /home 2>&1; ls -d /home/*/socai* 2>&1
echo "=== target ws ==="; WS="/mnt/d/BaiduNetdiskDownload/集成电路设计与分析-RouteB交付"; ls -d "$WS" 2>&1; ls "$WS" 2>&1 | head -5
echo "=== cpu ==="; nproc; free -g | head -2
