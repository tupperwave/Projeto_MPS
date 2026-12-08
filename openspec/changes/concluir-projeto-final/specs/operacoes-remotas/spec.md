# Spec Delta

## MODIFIED Requirements

### Requirement: RF05 — Executar comando remoto
O sistema DEVE permitir a execução não interativa de comandos via SSH em host autorizado e registrar a tentativa. A saída padrão e o erro apresentados ao cliente e registrados como evidência DEVEM ser limitados a 65.536 caracteres cada, incluindo o marcador de truncamento quando necessário.

**Prioridade:** Essencial
**Casos de uso:** UC03

#### Scenario: Comando executado
- **GIVEN** o host está alcançável, a sessão SSH foi autenticada e a operação foi autorizada
- **WHEN** o operador confirma o comando
- **THEN** o sistema executa com timeout e apresenta saída, erro e código de saída, registrando o resultado

#### Scenario: Autenticação ou conexão falha
- **GIVEN** o operador solicitou um comando remoto
- **WHEN** autenticação ou conexão falha
- **THEN** o sistema informa e registra a falha sem revelar credenciais

#### Scenario: Saída remota excede o limite
- **GIVEN** a saída padrão ou o erro da operação excede 65.536 caracteres
- **WHEN** o executor retorna o resultado ao cliente
- **THEN** cada campo excedente contém no máximo 65.536 caracteres e termina com o marcador de truncamento
