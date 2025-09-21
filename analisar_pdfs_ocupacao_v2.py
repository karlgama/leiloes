import pdfplumber
import os
import json
import re

def extrair_texto_pdf_plumber(caminho_pdf):
    """Extrai o texto de um arquivo PDF usando pdfplumber"""
    try:
        with pdfplumber.open(caminho_pdf) as pdf:
            texto_completo = ""
            
            for pagina in pdf.pages:
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
            
            return texto_completo
    except Exception as e:
        print(f"Erro ao ler {caminho_pdf}: {e}")
        return ""

def verificar_tamanho_arquivo(caminho_pdf):
    """Verifica o tamanho do arquivo para identificar possíveis problemas"""
    try:
        tamanho = os.path.getsize(caminho_pdf)
        return tamanho
    except:
        return 0

def buscar_termos_ocupacao(texto):
    """Busca por termos relacionados à ocupação do imóvel"""
    # Termos que podem indicar ocupação ou desocupação
    termos_ocupacao = [
        'ocupado', 'ocupada', 'ocupação', 'ocupante', 'habitado', 'habitada',
        'desocupado', 'desocupada', 'desocupação', 'vago', 'vaga', 'livre',
        'inquilino', 'locatário', 'morador', 'residente', 'habitação',
        'posse', 'uso', 'utilização', 'residência', 'moradia',
        'abandonado', 'abandono', 'sem ocupação', 'não ocupado',
        'com ocupante', 'sem ocupante', 'estado de conservação',
        'visitação', 'visita', 'acesso', 'chaves', 'entrega',
        'imissão', 'posse direta', 'posse indireta', 'vistoria'
    ]
    
    texto_lower = texto.lower()
    encontrados = {}
    
    for termo in termos_ocupacao:
        if termo in texto_lower:
            # Encontra o contexto onde o termo aparece
            padrao = rf'.{{0,150}}{re.escape(termo)}.{{0,150}}'
            matches = re.findall(padrao, texto_lower, re.IGNORECASE)
            if matches:
                encontrados[termo] = matches[:2]  # Primeiros 2 contextos
    
    return encontrados

def analisar_pdfs_detalhado():
    """Análise mais detalhada dos PDFs"""
    pasta_editais = r"c:\Users\kaiqu\projetos\scrapy\cotia\editais"
    
    # Lista todos os PDFs
    pdfs = [f for f in os.listdir(pasta_editais) if f.endswith('.pdf')]
    
    print(f"Total de PDFs encontrados: {len(pdfs)}")
    print("Analisando uma amostra de 15 PDFs...\n")
    
    resultados = {}
    arquivos_pequenos = []
    arquivos_grandes = []
    arquivos_com_erro = []
    
    for i, pdf in enumerate(pdfs[:15]):
        print(f"Analisando {i+1}/15: {pdf}")
        caminho_completo = os.path.join(pasta_editais, pdf)
        
        # Verifica tamanho do arquivo
        tamanho = verificar_tamanho_arquivo(caminho_completo)
        print(f"  Tamanho: {tamanho} bytes")
        
        if tamanho < 1000:  # Arquivos muito pequenos podem estar corrompidos
            arquivos_pequenos.append(pdf)
            print(f"  ⚠️ Arquivo muito pequeno (possivelmente corrompido)")
            continue
        elif tamanho > 1000000:  # Arquivos maiores que 1MB
            arquivos_grandes.append(pdf)
        
        texto = extrair_texto_pdf_plumber(caminho_completo)
        if texto:
            termos_encontrados = buscar_termos_ocupacao(texto)
            
            # Informações básicas sobre o conteúdo
            palavras_total = len(texto.split())
            linhas_total = len(texto.split('\n'))
            
            resultados[pdf] = {
                'tamanho_arquivo': tamanho,
                'palavras_total': palavras_total,
                'linhas_total': linhas_total,
                'termos_encontrados': termos_encontrados,
                'texto_inicio': texto[:800] + "..." if len(texto) > 800 else texto,
                'contem_termos_ocupacao': len(termos_encontrados) > 0
            }
            
            if termos_encontrados:
                print(f"  ✓ Encontrados {len(termos_encontrados)} termos relacionados à ocupação")
                for termo in list(termos_encontrados.keys())[:3]:
                    print(f"    - {termo}")
            else:
                print(f"  - Nenhum termo específico de ocupação encontrado")
                
            print(f"  Total de palavras: {palavras_total}")
            
        else:
            arquivos_com_erro.append(pdf)
            print(f"  ✗ Erro ao extrair texto")
    
    return resultados, arquivos_pequenos, arquivos_grandes, arquivos_com_erro

def analisar_estrutura_editais(resultados):
    """Analisa a estrutura comum dos editais"""
    print("\n=== ANÁLISE DA ESTRUTURA DOS EDITAIS ===")
    
    # Palavras mais comuns nos editais
    todas_palavras = {}
    
    for dados in resultados.values():
        if 'texto_inicio' in dados:
            texto = dados['texto_inicio'].lower()
            palavras = re.findall(r'\b\w+\b', texto)
            for palavra in palavras:
                if len(palavra) > 3:  # Ignora palavras muito pequenas
                    todas_palavras[palavra] = todas_palavras.get(palavra, 0) + 1
    
    print("Palavras mais frequentes nos editais:")
    for palavra, freq in sorted(todas_palavras.items(), key=lambda x: x[1], reverse=True)[:20]:
        print(f"  - {palavra}: {freq} vezes")
    
    return todas_palavras

def salvar_resultados(resultados, arquivos_problemas):
    """Salva os resultados da análise em um arquivo JSON"""
    dados_completos = {
        'analise_pdfs': resultados,
        'arquivos_pequenos': arquivos_problemas[0],
        'arquivos_grandes': arquivos_problemas[1],
        'arquivos_com_erro': arquivos_problemas[2],
        'estatisticas': {
            'total_analisados': len(resultados),
            'com_termos_ocupacao': len([r for r in resultados.values() if r.get('contem_termos_ocupacao', False)]),
            'problemas_total': len(arquivos_problemas[0]) + len(arquivos_problemas[2])
        }
    }
    
    with open('analise_ocupacao_pdfs_detalhada.json', 'w', encoding='utf-8') as f:
        json.dump(dados_completos, f, ensure_ascii=False, indent=2)
    
    print(f"\nResultados salvos em 'analise_ocupacao_pdfs_detalhada.json'")

if __name__ == "__main__":
    print("=== ANÁLISE DETALHADA DE PDFs - INFORMAÇÕES SOBRE OCUPAÇÃO ===\n")
    
    resultados, pequenos, grandes, erros = analisar_pdfs_detalhado()
    
    print("\n=== RESUMO DA ANÁLISE ===")
    print(f"PDFs analisados com sucesso: {len(resultados)}")
    print(f"PDFs com possíveis problemas (muito pequenos): {len(pequenos)}")
    print(f"PDFs grandes (>1MB): {len(grandes)}")
    print(f"PDFs com erro de leitura: {len(erros)}")
    
    if resultados:
        pdfs_com_termos = [pdf for pdf, dados in resultados.items() if dados.get('contem_termos_ocupacao', False)]
        print(f"PDFs com termos de ocupação: {len(pdfs_com_termos)}")
        
        if pdfs_com_termos:
            print("\nPDFs que contêm informações sobre ocupação:")
            for pdf in pdfs_com_termos:
                print(f"  - {pdf}")
                termos = list(resultados[pdf]['termos_encontrados'].keys())
                print(f"    Termos: {', '.join(termos[:5])}")
        
        # Análise da estrutura
        analisar_estrutura_editais(resultados)
    
    salvar_resultados(resultados, [pequenos, grandes, erros])
    
    print("\n=== EXEMPLOS DE CONTEÚDO ===")
    for pdf, dados in list(resultados.items())[:3]:
        print(f"\nPDF: {pdf}")
        print(f"Tamanho: {dados['tamanho_arquivo']} bytes")
        print(f"Palavras: {dados['palavras_total']}")
        print("Início do conteúdo:")
        print(dados['texto_inicio'][:400] + "...")
        if dados['termos_encontrados']:
            print("Contextos de ocupação encontrados:")
            for termo, contextos in list(dados['termos_encontrados'].items())[:2]:
                print(f"  - {termo}: {contextos[0][:150]}...")
