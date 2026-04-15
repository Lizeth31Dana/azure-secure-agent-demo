#!/usr/bin/env bash
set -e

mkdir -p ../reports

echo "Ejemplo de ejecucion de garak contra Azure OpenAI"
echo "Configura estas variables antes de ejecutar:"
echo "  AZURE_API_KEY"
echo "  AZURE_ENDPOINT"
echo "  AZURE_MODEL_NAME"
echo "  AZURE_DEPLOYMENT_NAME"

python -m garak \
  --target_type azure \
  --target_name "$AZURE_DEPLOYMENT_NAME" \
  --report_prefix ../reports/garak_run
