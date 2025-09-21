"""
Script para baixar editais usando Selenium - navega como um usuário real
"""
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import requests

def configurar_selenium():
    """Configura o driver do Selenium"""
    chrome_options = Options()
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36')
    
    # Para download automático de arquivos
    prefs = {
        "download.default_directory": os.path.join(os.getcwd(), "editais_selenium"),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    }
    chrome_options.add_experimental_option("prefs", prefs)
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def buscar_edital_por_numero(driver, numero_imovel):
    """
    Busca edital de um imóvel específico seguindo o fluxo real do site
    """
    try:
        print(f"🔍 Buscando edital para imóvel: {numero_imovel}")
        
        # 1. Acessar página inicial
        driver.get("https://venda-imoveis.caixa.gov.br/sistema/index.asp")
        wait = WebDriverWait(driver, 10)
        
        # 2. Navegar para a busca (simular cliques reais)
        time.sleep(2)
        
        # 3. Tentar encontrar o imóvel nos resultados
        # Primeiro, fazer uma busca geral ou ir para leilões
        try:
            # Clicar em "Leilões" se existir
            leiloes_link = driver.find_element(By.PARTIAL_LINK_TEXT, "Leilão")
            leiloes_link.click()
            time.sleep(3)
        except:
            print("⚠️ Link de leilões não encontrado, tentando busca geral")
        
        # 4. Procurar pelo número do imóvel na página
        page_source = driver.page_source
        
        if numero_imovel in page_source:
            print(f"✅ Imóvel {numero_imovel} encontrado na página!")
            
            # 5. Procurar por links de edital
            editais_links = []
            
            # Diferentes padrões de busca
            padroes = [
                "//a[contains(@href, 'edital')]",
                "//a[contains(@href, '.pdf')]", 
                "//a[contains(text(), 'Edital')]",
                "//a[contains(text(), 'PDF')]",
                "//a[contains(text(), 'Baixar')]",
                "//a[contains(@onclick, 'download')]"
            ]
            
            for padrao in padroes:
                try:
                    elementos = driver.find_elements(By.XPATH, padrao)
                    for elemento in elementos:
                        href = elemento.get_attribute('href')
                        texto = elemento.text
                        onclick = elemento.get_attribute('onclick')
                        
                        if href or onclick:
                            editais_links.append({
                                'elemento': elemento,
                                'href': href,
                                'texto': texto,
                                'onclick': onclick
                            })
                            print(f"📄 Link encontrado: {texto} - {href or onclick}")
                except Exception as e:
                    continue
            
            # 6. Tentar baixar os editais encontrados
            arquivos_baixados = []
            for i, link_info in enumerate(editais_links[:3]):  # Máximo 3 tentativas
                try:
                    print(f"🔽 Tentando baixar edital {i+1}...")
                    
                    # Clicar no link
                    driver.execute_script("arguments[0].click();", link_info['elemento'])
                    time.sleep(5)  # Aguardar download
                    
                    # Verificar se arquivo foi baixado
                    pasta_download = os.path.join(os.getcwd(), "editais_selenium")
                    if os.path.exists(pasta_download):
                        arquivos = os.listdir(pasta_download)
                        arquivos_pdf = [f for f in arquivos if f.endswith('.pdf')]
                        if arquivos_pdf:
                            print(f"✅ PDF baixado: {arquivos_pdf[-1]}")
                            arquivos_baixados.append(arquivos_pdf[-1])
                            break
                    
                except Exception as e:
                    print(f"❌ Erro ao baixar: {e}")
                    continue
            
            return arquivos_baixados
            
        else:
            print(f"❌ Imóvel {numero_imovel} não encontrado na página")
            return []
            
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        return []

def main():
    """Função principal para testar busca de editais"""
    
    # Criar pasta para downloads
    os.makedirs("editais_selenium", exist_ok=True)
    
    # Números de imóveis de leilão do Santos
    imoveis_leilao = [
        "844441642513-6",  # EDF JARDINOPOLIS  
        "844441511009-3"   # AREIA BRANCA
    ]
    
    driver = None
    try:
        driver = configurar_selenium()
        print("🚀 Selenium iniciado, buscando editais...")
        
        for numero_imovel in imoveis_leilao:
            print(f"\n{'='*50}")
            arquivos = buscar_edital_por_numero(driver, numero_imovel)
            
            if arquivos:
                print(f"✅ Sucesso! Baixados: {arquivos}")
            else:
                print(f"❌ Nenhum edital baixado para {numero_imovel}")
            
            time.sleep(3)  # Pausa entre buscas
            
    except Exception as e:
        print(f"❌ Erro fatal: {e}")
    finally:
        if driver:
            driver.quit()
            print("\n🏁 Selenium finalizado")

if __name__ == "__main__":
    main()
