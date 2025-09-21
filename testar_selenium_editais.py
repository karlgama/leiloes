#!/usr/bin/env python3
"""
Teste para verificar se o Selenium consegue acessar a página e encontrar editais
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import re

def testar_acesso_selenium():
    """Testa o acesso usando Selenium"""
    
    # Configurar Chrome para ser mais realista
    chrome_options = Options()
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
    
    driver = None
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # URL de teste
        url_teste = "https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnImovel=1444414705362"
        
        print(f"🔍 Acessando: {url_teste}")
        driver.get(url_teste)
        
        # Aguardar página carregar
        print("⏳ Aguardando página carregar...")
        time.sleep(5)
        
        # Verificar se não é CAPTCHA
        titulo = driver.title
        print(f"📄 Título da página: {titulo}")
        
        if "CAPTCHA" in titulo or "Bot Manager" in titulo:
            print("❌ Página ainda está bloqueada por CAPTCHA!")
            return False
        
        # Pegar HTML
        html_content = driver.page_source
        
        # Salvar HTML para análise
        with open('debug_selenium_html.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        print("💾 HTML salvo em: debug_selenium_html.html")
        
        # Buscar editais
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Padrão 1: Links com onclick ExibeDoc
        links_onclick = []
        for link in soup.find_all('a', onclick=True):
            onclick = link.get('onclick', '')
            if 'ExibeDoc' in onclick and '/editais/' in onclick:
                match = re.search(r"ExibeDoc\('([^']+)'\)", onclick)
                if match:
                    caminho = match.group(1)
                    if caminho.upper().endswith('.PDF'):
                        links_onclick.append(caminho)
        
        # Padrão 2: Regex no HTML completo
        edital_pattern = r"javascript:ExibeDoc\('(/editais/[^']*\.PDF)'\)"
        links_regex = re.findall(edital_pattern, html_content, re.IGNORECASE)
        
        print(f"\n📊 RESULTADOS:")
        print(f"  • Links onclick encontrados: {len(links_onclick)}")
        print(f"  • Links regex encontrados: {len(links_regex)}")
        
        if links_onclick:
            print("\n🔗 Links onclick:")
            for link in links_onclick:
                print(f"    - {link}")
        
        if links_regex:
            print("\n🔗 Links regex:")
            for link in links_regex:
                print(f"    - {link}")
        
        # Procurar por outros padrões de PDF
        pdf_pattern = r'href="[^"]*\.pdf[^"]*"'
        pdfs_gerais = re.findall(pdf_pattern, html_content, re.IGNORECASE)
        print(f"\n📋 PDFs gerais encontrados: {len(pdfs_gerais)}")
        
        # Verificar se existe texto "edital" na página
        texto_completo = soup.get_text().lower()
        ocorrencias_edital = texto_completo.count('edital')
        print(f"📝 Ocorrências da palavra 'edital': {ocorrencias_edital}")
        
        return len(links_onclick) > 0 or len(links_regex) > 0
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False
    
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    sucesso = testar_acesso_selenium()
    if sucesso:
        print("\n✅ Teste bem-sucedido! Editais encontrados.")
    else:
        print("\n❌ Teste falhou. Nenhum edital encontrado.")
