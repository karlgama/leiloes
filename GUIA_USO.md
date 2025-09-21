# 📖 Guia de Uso - Coletor de Imóveis Caixa

## 🚀 Comandos Principais

### Execução Básica (Cidade padrão: COTIA)
```bash
python main_final.py
```

### Especificar Cidade
```bash
python main_final.py --cidade SOROCABA
python main_final.py --cidade "SAO PAULO"
python main_final.py --cidade CAMPINAS
python main_final.py --cidade BAURU
```

### Ver Ajuda
```bash
python main_final.py --help
```

## 📊 Exemplos de Saída

### ✅ Execução Bem-Sucedida
```
🏠 COLETA COMPLETA DE IMÓVEIS CAIXA
============================================================
🚀 Iniciando coleta completa para COTIA
📁 Diretórios criados: cotia/
📁                     cotia/editais/
🚀 Configurando Selenium...
✅ Selenium configurado!

🏙️ Aplicando filtro para cidade: COTIA
✅ Filtro aplicado para COTIA

🔍 Coletando códigos de TODAS as páginas...
📋 Páginas encontradas: [1, 2, 3, 4, 5, 6, 7, 8, 9]
📋 Total de páginas encontradas: 9

📄 Processando página 1/9...
   ✅ 10 códigos coletados da página 1
   📊 Total acumulado: 10 códigos

📄 Processando página 2/9...
   ➡️ Navegando para página 2...
   ✅ Navegou para página 2
   ✅ 10 códigos coletados da página 2
   📊 Total acumulado: 20 códigos

[... continua para todas as páginas ...]

🎯 TOTAL DE CÓDIGOS COLETADOS: 86
🔐 Fechando Selenium...

🏃‍♂️ Processando 86 imóveis com requests diretos...

📍 [1/86] Processando imóvel: 1444414705362
   📄 Encontrados 1 editais
   📥 edital_1444414705362_20250920_204327_0.pdf
   ✅ ESTRADA DO TABOLEIRO VERDE...

[... continua para todos os imóveis ...]

✅ Processamento concluído: 86 imóveis processados
✅ Resultados salvos em: cotia\imoveis_cotia_2025-09-20.json

📊 ESTATÍSTICAS FINAIS:
🏠 Total de imóveis coletados: 86
📄 Imóveis com editais baixados: 86
❌ Imóveis sem editais: 0
📁 Total de arquivos baixados: 131

🏗️ TIPOS DE IMÓVEIS:
   Apartamento: 67
   Casa: 19

🎉 Coleta completa finalizada com sucesso!
============================================================
```

## 📁 Estrutura de Arquivos Criada

Após execução para COTIA:
```
cotia/
├── imoveis_cotia_2025-09-20.json    # Dados JSON de todos os imóveis
└── editais/                         # Pasta com todos os PDFs
    ├── edital_1444414705362_20250920_204327_0.pdf
    ├── edital_8555530443115_20250920_204330_0.pdf
    ├── edital_8555530443115_20250920_204331_1.pdf
    ├── edital_8555536426476_20250920_204334_0.pdf
    └── ... (131 arquivos PDF no total)
```

## 🔧 Parâmetros de Configuração

### Argumentos da Linha de Comando
- `--cidade NOME`: Define a cidade para busca (ex: `--cidade SOROCABA`)
- `--help`: Mostra informações de ajuda

### Configurações Internas (main_final.py)
```python
# Timeouts
TIMEOUT_NAVEGACAO = 10      # Tempo para elementos carregarem
TIMEOUT_PAGINA = 30         # Tempo para página completa

# Delays entre operações
time.sleep(2)               # Entre navegação de páginas
time.sleep(1)               # Entre downloads
```

## 🎯 Fluxo de Execução

1. **🚀 Inicialização**
   - Configura Selenium com ChromeDriver
   - Cria diretórios necessários
   - Aplica filtro da cidade

2. **🔍 Descoberta de Páginas**
   - Analisa elemento `<div id="paginacao">`
   - Identifica links `carregaListaImoveis(n)`
   - Determina total de páginas

3. **📄 Navegação Sequencial**
   - Processa página por página
   - Coleta códigos de imóveis
   - Salva HTML para debug

4. **🏃‍♂️ Processamento Híbrido**
   - Usa requests diretos para velocidade
   - Extrai dados de cada imóvel
   - Baixa editais automaticamente

5. **📊 Finalização**
   - Salva JSON com todos os dados
   - Gera estatísticas finais
   - Organiza arquivos por cidade

## 🚨 Códigos de Erro Comuns

### ChromeDriver não encontrado
```bash
ERROR: ChromeDriver not found
SOLUÇÃO: pip install webdriver-manager
```

### Timeout de navegação
```bash
ERROR: Timeout waiting for element
SOLUÇÃO: Aumentar TIMEOUT_NAVEGACAO no código
```

### Falha no filtro da cidade
```bash
ERROR: Cidade não encontrada
SOLUÇÃO: Verificar nome da cidade (use MAIÚSCULAS)
```

## 📈 Performance e Otimização

### Tempos Típicos de Execução
- **COTIA (86 imóveis, 9 páginas)**: ~8-10 minutos
- **SAO PAULO (varia)**: Proporcional ao número de imóveis
- **Cidades menores**: 3-5 minutos

### Fatores que Afetam Performance
1. **Número de páginas**: Mais páginas = mais tempo
2. **Quantidade de editais**: Cada PDF leva ~2-3 segundos
3. **Velocidade da internet**: Afeta downloads
4. **Carga do servidor**: Site da Caixa pode variar

### Dicas de Otimização
- Execute durante horários de menor tráfego
- Evite executar múltiplas instâncias simultaneamente
- Monitore uso de memória para cidades grandes

## 💡 Casos de Uso Recomendados

### 🏠 Pesquisa Imobiliária
```bash
python main_final.py --cidade CAMPINAS
python main_final.py --cidade SOROCABA
python main_final.py --cidade BAURU
```

### 📊 Análise de Mercado
Execute para múltiplas cidades e compare:
- Preços médios por região
- Tipos de imóveis mais comuns
- Disponibilidade por cidade

### 📋 Monitoramento Regular
Execute semanalmente para acompanhar:
- Novos imóveis disponíveis
- Mudanças de preços
- Remoção de imóveis do catálogo

---

**Para suporte e dúvidas, consulte o README.md principal do projeto** 🏠✨
