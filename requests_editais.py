"""
Abordagem alternativa: usar requests para analisar páginas específicas de leilão
"""
import requests
import re
from bs4 import BeautifulSoup
import os

def buscar_editais_requests(numero_imovel):
    """
    Tenta encontrar editais usando requests e análise de HTML
    Mais rápido que Selenium, mas pode ter limitações
    """
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
    })
    
    # URLs possíveis onde os editais podem estar
    urls_leilao = [
        "https://www.caixa.gov.br/voce/pessoa-fisica/casa-propria/leilao-eletronic/Paginas/default.aspx",
        "https://venda-imoveis.caixa.gov.br/sistema/",
        f"https://venda-imoveis.caixa.gov.br/sistema/busca.asp?numero={numero_imovel}",
    ]
    
    editais_encontrados = []
    
    for url in urls_leilao:
        try:
            print(f"🔍 Analisando: {url}")
            response = session.get(url, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Procurar pelo número do imóvel
                if numero_imovel in response.text:
                    print(f"✅ Imóvel {numero_imovel} encontrado em {url}")
                    
                    # Procurar links de PDF
                    links_pdf = soup.find_all('a', href=re.compile(r'\.pdf', re.I))
                    for link in links_pdf:
                        href = link.get('href')
                        if href:
                            if not href.startswith('http'):
                                href = f"https://venda-imoveis.caixa.gov.br{href}"
                            editais_encontrados.append(href)
                            print(f"📄 PDF encontrado: {href}")
                    
                    # Procurar outros padrões
                    links_edital = soup.find_all('a', string=re.compile(r'edital|download|baixar', re.I))
                    for link in links_edital:
                        href = link.get('href')
                        if href:
                            if not href.startswith('http'):
                                href = f"https://venda-imoveis.caixa.gov.br{href}"
                            editais_encontrados.append(href)
                            print(f"📄 Link de edital: {href}")
        
        except Exception as e:
            print(f"❌ Erro ao acessar {url}: {e}")
            continue
    
    # Baixar editais encontrados
    arquivos_baixados = []
    os.makedirs('editais', exist_ok=True)
    
    for i, url_edital in enumerate(set(editais_encontrados)):  # Remove duplicatas
        try:
            print(f"⬇️ Baixando edital {i+1}: {url_edital}")
            resp = session.get(url_edital, timeout=30)
            
            if resp.status_code == 200 and len(resp.content) > 1000:
                nome_arquivo = f"edital_{numero_imovel}_{i+1}.pdf"
                caminho = os.path.join('editais', nome_arquivo)
                
                with open(caminho, 'wb') as f:
                    f.write(resp.content)
                
                arquivos_baixados.append(nome_arquivo)
                print(f"✅ Baixado: {nome_arquivo}")
            else:
                print(f"❌ Falha no download ou arquivo inválido")
                
        except Exception as e:
            print(f"❌ Erro ao baixar {url_edital}: {e}")
    
    return arquivos_baixados

# Teste
if __name__ == "__main__":
    numero = "844441642513-6"  # Exemplo do Santos
    editais = buscar_editais_requests(numero)
    print(f"\n📊 Resultado: {len(editais)} editais baixados: {editais}")
