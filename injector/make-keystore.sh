#!/bin/sh
# 生成注入包的签名密钥（只做一次，之后一直用它，才能互相覆盖安装）
set -e
PASS=${1:-globalhook}
keytool -genkeypair -v \
  -keystore debug.keystore \
  -alias globalhook \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass "$PASS" -keypass "$PASS" \
  -dname "CN=GlobalHook, OU=ranxiaowu, O=globalhook, L=CN, ST=CN, C=CN"
echo "keystore 好了: debug.keystore"
