import os
import re
import json
from bs4 import BeautifulSoup

def analisar_arquivo_html(caminho_arquivo):
    """Analisa um arquivo HTML em busca de informações sobre ocupação"""
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        # Parse HTML
        soup = BeautifulSoup(conteudo, 'html.parser')
        
        # Remove scripts e styles para focar no conteúdo
        for script in soup(["script", "style"]):
            script.decompose()
        
        texto = soup.get_text()
        
        return texto, conteudo
    except Exception as e:
        print(f"Erro ao ler {caminho_arquivo}: {e}")
        return "", ""

def buscar_informacoes_ocupacao(texto):
    """Busca por informações específicas sobre ocupação do imóvel"""
    # Termos mais específicos para imóveis em leilão
    termos_ocupacao = [
        'ocupado', 'ocupada', 'ocupação', 'ocupante', 'habitado', 'habitada',
        'desocupado', 'desocupada', 'desocupação', 'vago', 'vaga', 'livre',
        'inquilino', 'locatário', 'morador', 'residente', 'habitação',
        'posse', 'uso', 'utilização', 'residência', 'moradia',
        'abandonado', 'abandono', 'sem ocupação', 'não ocupado',
        'com ocupante', 'sem ocupante', 'estado de conservação',
        'visitação', 'visita', 'vistoria', 'acesso', 'chaves', 'entrega',
        'imissão', 'posse direta', 'posse indireta',
        'estado do imóvel', 'condições do imóvel', 'situação do imóvel'
    ]
    
    # Expressões regulares mais específicas
    padroes_especificos = [
        r'im[óo]vel\s+(?:est[áa]\s+)?(?:ocupado|desocupado|vago|livre)',
        r'(?:ocupado|desocupado|vago|livre)\s+(?:pelo|pela|por)',
        r'estado\s+de\s+(?:ocupação|conservação)',
        r'situação\s+(?:de\s+)?(?:ocupação|posse)',
        r'im[óo]vel\s+(?:com|sem)\s+(?:ocupante|morador|inquilino)',
        r'vistoria\s+(?:do\s+)?im[óo]vel',
        r'acesso\s+(?:ao\s+)?im[óo]vel',
        r'entrega\s+(?:do\s+)?im[óo]vel'
    ]
    
    texto_lower = texto.lower()
    encontrados = {}
    
    # Busca por termos simples
    for termo in termos_ocupacao:
        if termo in texto_lower:
            # Encontra contexto expandido
            padrao = rf'.{{0,200}}{re.escape(termo)}.{{0,200}}'
            matches = re.findall(padrao, texto_lower, re.IGNORECASE)
            if matches:
                encontrados[termo] = matches[:2]
    
    # Busca por padrões específicos
    for padrao in padroes_especificos:
        matches = re.findall(padrao, texto_lower, re.IGNORECASE)
        if matches:
            encontrados[f"padrão_{padrao[:20]}"] = matches[:2]
    
    return encontrados

def extrair_dados_imovel(texto, conteudo_html):
    """Extrai dados específicos do imóvel"""
    dados = {}
    
    # Busca por número do imóvel
    numero_match = re.search(r'im[óo]vel\s*n[úu]mero?\s*:?\s*(\d+)', texto, re.IGNORECASE)
    if numero_match:
        dados['numero_imovel'] = numero_match.group(1)
    
    # Busca por endereço
    endereco_patterns = [
        r'endere[çc]o\s*:?\s*([^\n]+)',
        r'localiza[çc][ãa]o\s*:?\s*([^\n]+)',
        r'rua\s+([^\n]+)',
        r'avenida\s+([^\n]+)'
    ]
    
    for pattern in endereco_patterns:
        match = re.search(pattern, texto, re.IGNORECASE)
        if match:
            dados['endereco'] = match.group(1).strip()
            break
    
    # Busca por valor
    valor_patterns = [
        r'valor\s+m[íi]nimo\s*:?\s*(r\$?\s*[\d.,]+)',
        r'pre[çc]o\s*:?\s*(r\$?\s*[\d.,]+)',
        r'lance\s+m[íi]nimo\s*:?\s*(r\$?\s*[\d.,]+)'
    ]
    
    for pattern in valor_patterns:
        match = re.search(pattern, texto, re.IGNORECASE)
        if match:
            dados['valor'] = match.group(1).strip()
            break
    
    # Verifica se há formulários ou links importantes
    soup = BeautifulSoup(conteudo_html, 'html.parser')
    
    # Busca por links de edital ou documentos
    links = soup.find_all('a', href=True)
    links_relevantes = []
    for link in links:
        href = link.get('href', '').lower()
        texto_link = link.get_text().lower()
        if any(termo in href or termo in texto_link for termo in ['edital', 'documento', 'pdf', 'anexo']):
            links_relevantes.append({
                'href': link.get('href'),
                'texto': link.get_text().strip()
            })
    
    if links_relevantes:
        dados['links_documentos'] = links_relevantes[:5]  # Primeiros 5 links
    
    return dados

def analisar_amostra_arquivos():
    """Analisa uma amostra dos arquivos HTML"""
    pasta_editais = r"c:\Users\kaiqu\projetos\scrapy\cotia\editais"
    
    arquivos = [f for f in os.listdir(pasta_editais) if f.endswith('.pdf')]
    print(f"Total de arquivos encontrados: {len(arquivos)}")
    print("Analisando os primeiros 10 arquivos...\n")
    
    resultados = {}
    
    for i, arquivo in enumerate(arquivos[:10]):
        print(f"Analisando {i+1}/10: {arquivo}")
        caminho_completo = os.path.join(pasta_editais, arquivo)
        
        texto, html = analisar_arquivo_html(caminho_completo)
        
        if texto:
            # Busca informações sobre ocupação
            termos_ocupacao = buscar_informacoes_ocupacao(texto)
            
            # Extrai dados básicos do imóvel
            dados_imovel = extrair_dados_imovel(texto, html)
            
            # Estatísticas básicas
            palavras_total = len(texto.split())
            
            resultados[arquivo] = {
                'dados_imovel': dados_imovel,
                'termos_ocupacao': termos_ocupacao,
                'estatisticas': {
                    'palavras_total': palavras_total,
                    'tamanho_html': len(html)
                },
                'amostra_texto': texto[:1000] + "..." if len(texto) > 1000 else texto,
                'contem_info_ocupacao': len(termos_ocupacao) > 0
            }
            
            print(f"  ✓ Processado - {palavras_total} palavras")
            if dados_imovel:
                print(f"    Dados: {list(dados_imovel.keys())}")
            if termos_ocupacao:
                print(f"    ✓ Encontrados {len(termos_ocupacao)} indicadores de ocupação")
            else:
                print(f"    - Nenhum indicador específico de ocupação")
        else:
            print(f"  ✗ Erro ao processar")
    
    return resultados

def salvar_analise(resultados):
    """Salva os resultados da análise"""
    with open('analise_html_ocupacao.json', 'w', encoding='utf-8') as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    
    print(f"\nResultados salvos em 'analise_html_ocupacao.json'")

if __name__ == "__main__":
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        print("Instalando BeautifulSoup...")
        import subprocess
        subprocess.check_call(["pip", "install", "--user", "beautifulsoup4"])
        from bs4 import BeautifulSoup
    
    print("=== ANÁLISE DE ARQUIVOS HTML - INFORMAÇÕES SOBRE OCUPAÇÃO ===\n")
    
    resultados = analisar_amostra_arquivos()
    
    print("\n=== RESUMO GERAL ===")
    print(f"Arquivos processados: {len(resultados)}")
    
    arquivos_com_ocupacao = [nome for nome, dados in resultados.items() 
                           if dados.get('contem_info_ocupacao', False)]
    
    print(f"Arquivos com informações de ocupação: {len(arquivos_com_ocupacao)}")
    
    if arquivos_com_ocupacao:
        print("\nArquivos que contêm informações sobre ocupação:")
        for arquivo in arquivos_com_ocupacao:
            print(f"  - {arquivo}")
            dados = resultados[arquivo]
            if dados['dados_imovel']:
                print(f"    Imóvel: {dados['dados_imovel'].get('numero_imovel', 'N/A')}")
                print(f"    Endereço: {dados['dados_imovel'].get('endereco', 'N/A')[:50]}...")
        
        # Termos mais comuns
        todos_termos = {}
        for dados in resultados.values():
            for termo in dados['termos_ocupacao'].keys():
                todos_termos[termo] = todos_termos.get(termo, 0) + 1
        
        if todos_termos:
            print("\nTermos de ocupação mais frequentes:")
            for termo, freq in sorted(todos_termos.items(), key=lambda x: x[1], reverse=True)[:10]:
                print(f"  - {termo}: {freq} vezes")
    
    salvar_analise(resultados)
    
    print("\n=== EXEMPLOS DE CONTEÚDO ===")
    for arquivo, dados in list(resultados.items())[:2]:
        print(f"\nArquivo: {arquivo}")
        if dados['dados_imovel']:
            print("Dados do imóvel encontrados:")
            for chave, valor in dados['dados_imovel'].items():
                print(f"  {chave}: {valor}")
        
        if dados['termos_ocupacao']:
            print("Indicadores de ocupação:")
            for termo, contextos in list(dados['termos_ocupacao'].items())[:3]:
                print(f"  - {termo}: {contextos[0][:100]}...")
        
        print("Amostra do conteúdo:")
        print(dados['amostra_texto'][:300] + "...")
