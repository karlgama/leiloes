import PyPDF2
import os
import json
import re

def extrair_texto_pdf(caminho_pdf):
    """Extrai o texto de um arquivo PDF"""
    try:
        with open(caminho_pdf, 'rb') as arquivo:
            leitor = PyPDF2.PdfReader(arquivo)
            texto_completo = ""
            
            for pagina in leitor.pages:
                texto_completo += pagina.extract_text() + "\n"
            
            return texto_completo
    except Exception as e:
        print(f"Erro ao ler {caminho_pdf}: {e}")
        return ""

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
        'imissão', 'posse direta', 'posse indireta'
    ]
    
    texto_lower = texto.lower()
    encontrados = {}
    
    for termo in termos_ocupacao:
        if termo in texto_lower:
            # Encontra o contexto onde o termo aparece
            padrao = rf'.{{0,100}}{re.escape(termo)}.{{0,100}}'
            matches = re.findall(padrao, texto_lower, re.IGNORECASE)
            if matches:
                encontrados[termo] = matches[:3]  # Primeiros 3 contextos
    
    return encontrados

def analisar_amostra_pdfs():
    """Analisa uma amostra de PDFs para verificar informações sobre ocupação"""
    pasta_editais = r"c:\Users\kaiqu\projetos\scrapy\cotia\editais"
    
    # Lista todos os PDFs
    pdfs = [f for f in os.listdir(pasta_editais) if f.endswith('.pdf')]
    
    print(f"Total de PDFs encontrados: {len(pdfs)}")
    print("Analisando uma amostra de 10 PDFs...\n")
    
    # Analisa os primeiros 10 PDFs como amostra
    resultados = {}
    
    for i, pdf in enumerate(pdfs[:10]):
        print(f"Analisando {i+1}/10: {pdf}")
        caminho_completo = os.path.join(pasta_editais, pdf)
        
        texto = extrair_texto_pdf(caminho_completo)
        if texto:
            termos_encontrados = buscar_termos_ocupacao(texto)
            
            if termos_encontrados:
                resultados[pdf] = {
                    'termos_encontrados': termos_encontrados,
                    'texto_amostra': texto[:500] + "..." if len(texto) > 500 else texto
                }
                print(f"  ✓ Encontrados termos relacionados à ocupação")
            else:
                print(f"  - Nenhum termo específico de ocupação encontrado")
                # Ainda assim, guarda uma amostra do texto para análise
                resultados[pdf] = {
                    'termos_encontrados': {},
                    'texto_amostra': texto[:500] + "..." if len(texto) > 500 else texto
                }
        else:
            print(f"  ✗ Erro ao extrair texto")
    
    return resultados

def salvar_resultados(resultados):
    """Salva os resultados da análise em um arquivo JSON"""
    with open('analise_ocupacao_pdfs.json', 'w', encoding='utf-8') as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    
    print(f"\nResultados salvos em 'analise_ocupacao_pdfs.json'")

if __name__ == "__main__":
    print("=== ANÁLISE DE PDFs - INFORMAÇÕES SOBRE OCUPAÇÃO ===\n")
    
    resultados = analisar_amostra_pdfs()
    
    print("\n=== RESUMO DA ANÁLISE ===")
    
    pdfs_com_termos = [pdf for pdf, dados in resultados.items() if dados['termos_encontrados']]
    
    print(f"PDFs analisados: {len(resultados)}")
    print(f"PDFs com termos de ocupação: {len(pdfs_com_termos)}")
    
    if pdfs_com_termos:
        print("\nTermos mais frequentes encontrados:")
        todos_termos = {}
        for dados in resultados.values():
            for termo in dados['termos_encontrados'].keys():
                todos_termos[termo] = todos_termos.get(termo, 0) + 1
        
        for termo, freq in sorted(todos_termos.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {termo}: {freq} vezes")
    
    salvar_resultados(resultados)
    
    print("\n=== EXEMPLOS DE CONTEXTO ===")
    for pdf, dados in list(resultados.items())[:3]:
        print(f"\nPDF: {pdf}")
        print("Amostra do texto:")
        print(dados['texto_amostra'][:300] + "...")
        if dados['termos_encontrados']:
            print("Termos encontrados:")
            for termo, contextos in dados['termos_encontrados'].items():
                print(f"  - {termo}: {contextos[0][:100]}...")
