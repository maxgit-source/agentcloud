#!/bin/bash
# Script para compilar el proyecto Java

echo "Compilando proyecto Java Spring..."

cd "$(dirname "$0")"

mvn clean compile

echo "Compilación completada"