# 🏠 Sistema Completo de Coleta e Análise de Imóveis da Caixa

**Projeto de coleta automatizada e análise de dados de imóveis da Caixa Econômica Federal** - Sistema híbrido com Se## 🚨 Informações Importantes

### ⚖️ Uso Responsável
1. **Termos de uso**: Respeita os termos da Caixa Econô## 📈 Evolução do Projeto

### 🚀 Versões e Melhorias
| Versão | Arquivo | Tecnologia | Recursos | Status |
|--------|---------|------------|----------|--------|
| v1.0 | `main.py` | Scrapy puro | Básico, 1 página | ✅ Funcional |
| v2.0 | `main_final.py` | Selenium + Requests | Completo, todas páginas, PDFs | ✅ **ATUAL** |
| v3.0 | Jupyter | Análise de dados | Processamento PDFs, ML | ✅ Implementado |

### 🎯 Conquistas do Projeto
- [x] **Coleta automatizada completa** (86 imóveis COTIA)
- [x] **Download de todos os editais** (131 PDFs organizados)
- [x] **Sistema híbrido otimizado** (Selenium + Requests)
- [x] **Análise de dados avançada** (Jupyter Notebook)
- [x] **Documentação completa** (README + Guia de uso)
- [x] **Versionamento Git** (Histórico completo de desenvolvimento)

## 💡 Casos de Uso Práticos

### 🏠 Para Investidores Imobiliários
- Monitor de novos leilões disponíveis
- Análise de preços por região
- Download automático de documentação
- Histórico de disponibilidade de imóveis

### 📊 Para Pesquisadores
- Análise de mercado imobiliário
- Estudos de ocupação urbana  
- Tendências de preços regionais
- Dataset estruturado para análises

### 🤖 Para Desenvolvedores
- Base para sistemas de monitoramento
- Exemplo de web scraping avançado
- Integração com APIs de análise
- Template para outros sites de leilão

## 🌟 Contribuições e Contato

### 📧 Suporte
- **Issues**: Use o GitHub Issues para reportar bugs
- **Melhorias**: Pull Requests são bem-vindos
- **Documentação**: Contribuições para docs são valiosas

### 🔗 Links Úteis
- **Repositório**: `karlgama/leiloes`
- **Guia Completo**: `GUIA_USO.md`
- **Análise**: `analise_ocupacao_imoveis.ipynb`
- **Site Oficial**: [Caixa Econômica Federal](https://venda-imoveis.caixa.gov.br)

---

**🏠 Sistema Completo de Coleta e Análise de Imóveis da Caixa - v2.0** ✨

*Projeto desenvolvido com foco em automação, completude e análise inteligente de dados imobiliários.*

**⚡ Status: PROJETO COMPLETO E FUNCIONAL** | **📅 Última atualização: Setembro 2025**Rate limiting**: Delays automáticos para não sobrecarregar servidores
3. **Dados públicos**: Coleta apenas informações já disponíveis publicamente
4. **Uso educacional**: Destinado para pesquisa e análise de mercado

### 📋 Pré-requisitos
- **Python 3.7+**: Versão testada (recomendado 3.8+)
- **Chrome Browser**: Necessário para Selenium WebDriver
- **Conexão estável**: Para downloads dos PDFs (131 arquivos)
- **Espaço em disco**: ~50MB para dados completos de uma cidade

## 🐛 Solução de Problemas

### ❌ Erros Comuns e Soluções
```bash
# ChromeDriver não encontrado
❌ Erro: ChromeDriver not found
✅ Solução: pip install webdriver-manager

# Timeout de navegação  
❌ Erro: TimeoutException waiting for element
✅ Solução: Verificar conexão / Aumentar TIMEOUT_NAVEGACAO

# Falha no download de PDFs
❌ Erro: Failed to download PDF
✅ Solução: Verificar espaço em disco / Conexão estável

# Cidade não encontrada
❌ Erro: Cidade não encontrada no mapeamento
✅ Solução: Usar nomes em MAIÚSCULAS (ex: "SAO PAULO")
```

### 🔍 Debug e Logs
- **Arquivos HTML**: `debug_pagina_X.html` salvos automaticamente
- **Logs detalhados**: Terminal com emojis para fácil acompanhamento  
- **Browser debugging**: Opção `detach=True` mantém browser aberto
- **Progress tracking**: Contador de páginas e imóveis processadosdownload automático de editais e análise de ocupação via Jupyter Notebook.

## 🎯 Status do Projeto

**✅ PROJETO COMPLETO E FUNCIONAL**

- 🏠 **86 imóveis coletados** em COTIA (setembro 2025)
- 📄 **131 editais PDF** baixados automaticamente  
- 📊 **Sistema de análise** implementado com Jupyter
- 🤖 **Navegação automática** por todas as páginas
- 📁 **Organização completa** por cidade

## 🚀 Funcionalidades Implementadas

### 🔧 Coleta Automatizada (`main_final.py`)
- ✅ **Navegação inteligente**: Detecta e processa todas as páginas automaticamente
- ✅ **Sistema híbrido**: Selenium para SPA + Requests diretos para velocidade
- ✅ **Download automático**: Todos os editais PDF baixados e organizados
- ✅ **Paginação completa**: Usa JavaScript `carregaListaImoveis(n)` para navegação
- ✅ **Organização por cidade**: Diretórios separados com subpastas para editais
- ✅ **Tratamento de erros**: Retry automático e logs detalhados

### 📊 Análise de Dados (`analise_ocupacao_imoveis.ipynb`)
- ✅ **Processamento de PDFs**: Extração de texto dos editais
- ✅ **Busca por ocupação**: Identifica palavras-chave sobre status dos imóveis
- ✅ **Visualizações**: Gráficos e estatísticas dos achados
- ✅ **Análise cruzada**: Combina dados JSON com conteúdo dos PDFs
- ✅ **Relatórios**: Resultados salvos em CSV para análise posterior

## � Dados Disponíveis (Setembro 2025)

### 🏠 Imóveis COTIA Coletados
- **Total**: 86 imóveis processados
- **Apartamentos**: 67 unidades
- **Casas**: 19 unidades
- **Editais PDF**: 131 arquivos baixados
- **Taxa de sucesso**: 100% (todos com editais)

### 📋 Campos Extraídos por Imóvel
- **Código único**: Identificação da Caixa
- **Endereço completo**: Localização detalhada
- **Valores**: Mínimo e de avaliação
- **Características**: Tipo e número de quartos
- **Documentação**: Links e editais em PDF
- **Metadados**: Data de coleta e timestamps

## 🗂️ Estrutura do Projeto

```
📁 projeto/
├── 🐍 main_final.py                    # Script principal de coleta
├── 📓 analise_ocupacao_imoveis.ipynb   # Análise via Jupyter
├── 📋 GUIA_USO.md                     # Guia detalhado de uso
├── ⚙️ requirements_selenium.txt        # Dependências
├── 🏠 cotia/                          # Dados coletados
│   ├── 📄 imoveis_cotia_2025-09-20.json
│   └── 📁 editais/                    # 131 PDFs
│       ├── edital_1444414705362_*.pdf
│       └── ... (todos os editais)
├── 🔧 main.py                         # Versão Scrapy (legado)
└── 📊 debug_*.html                    # Arquivos de debug
```

## 🛠️ Como Usar

### 📦 Instalação Rápida
```bash
# 1. Clonar repositório
git clone https://github.com/karlgama/leiloes.git
cd leiloes

# 2. Instalar dependências
pip install -r requirements_selenium.txt

# 3. Executar coleta (cidade padrão: COTIA)
python main_final.py

# 4. Ver resultados
# JSON: cotia/imoveis_cotia_2025-09-20.json
# PDFs: cotia/editais/ (131 arquivos)
```

### 🏙️ Coletar Outras Cidades
```bash
python main_final.py --cidade SOROCABA
python main_final.py --cidade "SAO PAULO"
python main_final.py --cidade CAMPINAS
python main_final.py --cidade BAURU
```

### 📊 Análise de Dados (Jupyter)
```bash
# Abrir notebook de análise
jupyter notebook analise_ocupacao_imoveis.ipynb

# Ou usar Anaconda/VS Code
# O notebook analisa ocupação dos imóveis via PDFs
```

### 📖 Documentação Completa
```bash
# Ver todas as opções
python main_final.py --help

# Consultar guia detalhado
# Arquivo: GUIA_USO.md
```

## � Resultados Comprovados - COTIA

### ✅ Última Execução (20/09/2025)
```
🏠 Total de imóveis coletados: 86
📄 Imóveis com editais baixados: 86  
❌ Imóveis sem editais: 0
📁 Total de arquivos baixados: 131
📄 Navegação: 9 páginas processadas
⏱️ Tempo de execução: ~8 minutos

🏗️ Distribuição por tipo:
   Apartamento: 67 (77.9%)
   Casa: 19 (22.1%)

💰 Faixas de valor encontradas:
   R$ 50.000 - R$ 500.000 (residencial)
   Valores de avaliação disponíveis
```

### 📈 Performance do Sistema
- **Velocidade**: ~10 imóveis/minuto (híbrido Selenium+Requests)
- **Confiabilidade**: 100% de sucesso nos downloads
- **Escalabilidade**: Testado com 9 páginas, suporta cidades maiores
- **Organização**: Auto-criação de diretórios por cidade

## 🔬 Análise Avançada - Jupyter Notebook

### 📓 `analise_ocupacao_imoveis.ipynb`
**Notebook completo para análise de ocupação dos imóveis**

#### 🎯 Funcionalidades Implementadas:
- ✅ **Processamento de PDFs**: Extração automática de texto dos 131 editais
- ✅ **Busca inteligente**: Palavras-chave relacionadas à ocupação
- ✅ **Análise estatística**: Distribuições e correlações
- ✅ **Visualizações**: Gráficos interativos com matplotlib/seaborn
- ✅ **Export de dados**: Resultados em CSV para análise posterior

#### � Palavras-chave Pesquisadas:
```python
ocupado, ocupada, vazio, vazia, desocupado, habitado, 
morador, residente, inquilino, alugado, locado, cedido, 
livre, disponível, bem ocupado, imóvel vazio...
```

#### 📊 Outputs Gerados:
- **CSV**: `analise_ocupacao_resultado.csv`
- **Gráficos**: Distribuições, correlações, estatísticas
- **Relatório**: Conclusões e próximos passos automáticos

## ⚙️ Arquitetura Técnica

### 🎯 Sistema Híbrido Otimizado
```mermaid
graph LR
    A[Selenium WebDriver] --> B[Navegação SPA]
    B --> C[Detecção Páginas]
    C --> D[Coleta Códigos]
    D --> E[Requests Diretos]
    E --> F[Download PDFs]
    F --> G[Organização Files]
```

### 🔧 Stack Tecnológico
- **Frontend Automation**: Selenium 4.27.1 + ChromeDriver
- **HTTP Requests**: requests + BeautifulSoup4  
- **Data Analysis**: pandas + numpy + jupyter
- **PDF Processing**: pdfplumber + PyPDF2
- **Visualization**: matplotlib + seaborn
- **File Management**: pathlib + json + csv

## � Resultados de Exemplo

### ✅ Coleta Bem-Sucedida - COTIA:
```
🏠 Total de imóveis coletados: 86
📄 Imóveis com editais baixados: 86  
❌ Imóveis sem editais: 0
📁 Total de arquivos baixados: 131
📄 Navegação: 9 páginas processadas

🏗️ Distribuição por tipo:
   Apartamento: 67
   Casa: 19
```

## � Recursos Avançados

### 🤖 Navegação Inteligente:
- Detecta automaticamente o número total de páginas
- Navega sequencialmente usando JavaScript `carregaListaImoveis(n)`
- Aguarda carregamento completo de cada página
- Evita duplicação de dados

### 📥 Download Automático:
- Identifica todos os editais disponíveis por imóvel
- Nomeia arquivos com timestamp e identificação única
- Organiza por diretórios de cidade
- Tratamento de erros para downloads falhados

### 🎛️ Configurações Personalizáveis:
```python
# Timeouts configuráveis
TIMEOUT_NAVEGACAO = 10  # segundos para elementos carregarem
TIMEOUT_PAGINA = 30     # segundos para página completa

# Delays para evitar sobrecarga
time.sleep(2)  # Entre navegações de página
time.sleep(1)  # Entre downloads de editais
```

## 🚨 Informações Importantes

### ⚖️ Uso Responsável:
1. **Respeite os termos de uso** do site da Caixa Econômica Federal
2. **Limite de frequência**: Sistema inclui delays para não sobrecarregar o servidor
3. **Uso educacional/pessoal**: Destinado para pesquisa e uso próprio
4. **Dados públicos**: Coleta apenas informações já disponíveis publicamente

### 🔧 Requisitos do Sistema:
- **Windows/Linux/Mac**: Compatível com qualquer SO
- **Python 3.7+**: Versão mínima recomendada
- **Chrome Browser**: Necessário para Selenium WebDriver
- **Conexão estável**: Para downloads de PDFs

## � Solução de Problemas

### Erros Comuns:
```bash
# ChromeDriver não encontrado:
pip install webdriver-manager

# Timeout de navegação:
# Aumentar TIMEOUT_NAVEGACAO no código

# Falha no download de editais:
# Verificar conexão e espaço em disco
```

### 🔍 Debug e Logs:
- Arquivos `debug_pagina_X.html` salvos para análise
- Logs detalhados no terminal com emojis para fácil acompanhamento
- Browser pode ser mantido aberto para inspeção manual

## � Comparação de Versões

| Versão | Tecnologia | Velocidade | Recursos |
|--------|------------|------------|----------|
| `main.py` | Scrapy puro | ⭐⭐ | Básico, 1 página |
| `main_final.py` | Selenium + Requests | ⭐⭐⭐⭐⭐ | Completo, todas páginas, PDFs |

## 💡 Dicas de Uso Avançado

1. **Múltiplas cidades**: Execute o script para diferentes cidades em sequência
2. **Análise de dados**: Use os JSONs gerados para análise de mercado imobiliário
3. **Acompanhamento**: Execute periodicamente para monitorar novos imóveis
4. **Backup**: Mantenha backup dos editais baixados (são documentos oficiais)

---

**🏠 Sistema completo para coleta de imóveis da Caixa Econômica Federal - Versão 2.0** ✨

*Desenvolvido com foco em eficiência, completude e organização dos dados coletados.*
