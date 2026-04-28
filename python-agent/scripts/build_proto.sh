#!/bin/bash
# Script para compilar archivos proto

PROTO_DIR="../shared/proto"
OUTPUT_DIR="src/grpc/generated"

echo "Compilando archivos proto..."

mkdir -p $OUTPUT_DIR

python -m grpc_tools.protoc \
    -I$PROTO_DIR \
    --python_out=$OUTPUT_DIR \
    --grpc_python_out=$OUTPUT_DIR \
    $PROTO_DIR/agent.proto

echo "Proto compilado en $OUTPUT_DIR"
ls -la $OUTPUT_DIR