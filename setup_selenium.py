"""
Script para configurar Selenium automaticamente
"""
import subprocess
import sys
import os

def instalar_dependencias():
    """Instala as dependências necessárias"""
    print("📦 Instalando dependências do Selenium...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements_selenium.txt"])
        print("✅ Dependências instaladas com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False

def configurar_chromedriver():
    """Configura o ChromeDriver automaticamente"""
    print("🔧 Configurando ChromeDriver...")
    
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        
        # Baixar e configurar ChromeDriver
        driver_path = ChromeDriverManager().install()
        print(f"✅ ChromeDriver instalado em: {driver_path}")
        
        # Testar se funciona
        service = Service(driver_path)
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        
        driver = webdriver.Chrome(service=service, options=options)
        driver.get("https://www.google.com")
        driver.quit()
        
        print("✅ Selenium configurado e testado com sucesso!")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao configurar ChromeDriver: {e}")
        return False

def main():
    print("🚀 Configurando Selenium para download de editais...\n")
    
    # 1. Instalar dependências
    if not instalar_dependencias():
        return False
    
    # 2. Configurar ChromeDriver
    if not configurar_chromedriver():
        return False
    
    print("\n🎉 Configuração concluída!")
    print("\n📖 Como usar:")
    print("1. Execute o script principal: python main.py --cidade 'SANTOS'")
    print("2. Para teste dedicado: python selenium_editais.py")
    print("3. Os editais serão baixados na pasta 'editais/'")
    
    return True

if __name__ == "__main__":
    main()
