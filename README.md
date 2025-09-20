# 🏠 Scrapy de Imóveis da Caixa Econômica Federal

Este scrapy coleta informações sobre imóveis disponíveis para venda pela Caixa Econômica Federal no estado de São Paulo.

## 🚀 Funcionalidades

- ✅ **Busca dinâmica por cidade**: Suporte para todas as 241 cidades disponíveis em SP
- ✅ **Coleta completa de dados**: Título, valores, tipo, número do imóvel, endereço e links
- ✅ **Sistema robusto**: Tratamento de erros, retry automático e logs detalhados
- ✅ **Arquivos organizados**: Gera arquivo JSON específico para cada cidade

## 📋 Dados Coletados

Para cada imóvel, o sistema coleta:
- **Título**: Nome do empreendimento/localização
- **Valor mínimo**: Preço mínimo de venda
- **Valor de avaliação**: Valor avaliado (quando disponível)
- **Tipo e quartos**: Tipo do imóvel e número de quartos
- **Número do imóvel**: Identificação única
- **Endereço**: Endereço completo
- **Link detalhes**: URL para página de detalhes
- **Link edital**: URL para download do edital (quando disponível)

## 🛠️ Uso

### Buscar imóveis em uma cidade específica:
```bash
python main.py --cidade "COTIA"
python main.py --cidade "SOROCABA" 
python main.py --cidade "SAO PAULO"
```

### Usar cidade padrão (COTIA):
```bash
python main.py
```

### Listar todas as cidades disponíveis:
```bash
python main.py --listar-cidades
```

### Ver ajuda:
```bash
python main.py --help
```

## 📁 Arquivos de Saída

Os dados são salvos em formato JSON com nome baseado na cidade:
- `imoveis_cotia.json` - Para Cotia
- `imoveis_sorocaba.json` - Para Sorocaba
- `imoveis_sao_paulo.json` - Para São Paulo

## ⚙️ Configurações Técnicas

- **Delay entre requisições**: 2 segundos (evita sobrecarga do servidor)
- **Retry automático**: 3 tentativas para requisições falhadas
- **User-Agent**: Simula navegador Chrome para melhor compatibilidade
- **Cookies habilitados**: Mantém sessão durante a coleta

## 🔧 Dependências

```bash
pip install scrapy requests
```

## 📊 Exemplos de Resultados

### Cotia: 86 imóveis encontrados
### Sorocaba: 94 imóveis encontrados
### São Paulo: (Varia conforme disponibilidade)

## 🚨 Observações Importantes

1. **Respecte os termos de uso** do site da Caixa Econômica Federal
2. **Use com moderação** - O sistema inclui delays para não sobrecarregar o servidor
3. **Dados em tempo real** - Os resultados refletem a disponibilidade atual de imóveis
4. **Estado de São Paulo apenas** - Limitado às cidades de SP conforme API da Caixa

## 💡 Dicas de Uso

- Use `--listar-cidades` primeiro para ver todas as opções disponíveis
- Nomes de cidade devem ser escritos em MAIÚSCULAS
- O sistema é inteligente e encontra correspondências exatas
- Logs detalhados ajudam a acompanhar o progresso da coleta

## 🐛 Solução de Problemas

Se encontrar erros:
1. Verifique se o nome da cidade está correto usando `--listar-cidades`
2. Aguarde alguns minutos antes de tentar novamente
3. Verifique sua conexão com a internet
4. Os logs do Scrapy fornecem informações detalhadas sobre erros

---

**Desenvolvido para facilitar a busca de imóveis da Caixa Econômica Federal** 🏠✨
