#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
COLETA COMPLETA DE IMÓVEIS CAIXA - VERSÃO FINAL
- Selenium para navegação e paginação completa
- Coleta TODOS os imóveis de uma cidade
- Organização em diretórios por cidade
- Download automático de editais
"""

import time
import os
import json
import argparse
import re
import requests
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

class ImoveisCaixaCompleto:
    def __init__(self, cidade):
        self.cidade = cidade.upper()
        self.driver = None
        self.wait = None
        self.imoveis_data = []
        self.diretorio_cidade = None
        self.city_mapping = {
            'COTIA': '9262',
            'SANTOS': '9859',
            'SAO PAULO': '9298',
            'OSASCO': '9298',
            'GUARULHOS': '9298'
        }
    
    def criar_estrutura_diretorios(self):
        """Cria estrutura de diretórios para a cidade"""
        self.diretorio_cidade = self.cidade.lower()
        
        # Criar diretório principal da cidade
        os.makedirs(self.diretorio_cidade, exist_ok=True)
        
        # Criar subdiretório para editais
        os.makedirs(os.path.join(self.diretorio_cidade, "editais"), exist_ok=True)
        
        print(f"📁 Diretórios criados: {self.diretorio_cidade}/")
        print(f"📁                     {self.diretorio_cidade}/editais/")
    
    def configurar_selenium(self):
        """Configura Selenium otimizado"""
        print("🚀 Configurando Selenium...")
        
        try:
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-images')
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            # Remover --headless para poder ver a navegação
            options.add_experimental_option("detach", True)  # Manter janela aberta para debug
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 20)
            
            print("✅ Selenium configurado!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao configurar Selenium: {e}")
            return False
    
    def acessar_site_e_filtrar(self):
        """Acessa site e aplica filtro da cidade"""
        try:
            url = "https://venda-imoveis.caixa.gov.br/sistema/busca-imovel.asp?hdnOrigem=banner&hdnNumTipoVenda=33&hdnEstado=SP&hdnLocalidade=9859"
            self.driver.get(url)
            time.sleep(3)
            
            print(f"🏙️ Aplicando filtro para cidade: {self.cidade}")
            
            # Clicar em Alterar
            alterar_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#altera_0 a")))
            alterar_btn.click()
            time.sleep(2)
            
            # Selecionar cidade
            cidade_select = self.wait.until(EC.presence_of_element_located((By.ID, "cmb_cidade")))
            select = Select(cidade_select)
            city_value = self.city_mapping.get(self.cidade)
            
            if not city_value:
                print(f"❌ Cidade {self.cidade} não encontrada no mapeamento")
                return False
            
            select.select_by_value(city_value)
            time.sleep(1)
            
            # Próximo 1
            next_btn1 = self.wait.until(EC.element_to_be_clickable((By.ID, "btn_next0")))
            next_btn1.click()
            time.sleep(2)
            
            # Próximo 2
            next_btn2 = self.wait.until(EC.element_to_be_clickable((By.ID, "btn_next1")))
            next_btn2.click()
            time.sleep(5)
            
            print(f"✅ Filtro aplicado para {self.cidade}")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao aplicar filtro: {e}")
            return False
    
    def coletar_todos_codigos(self):
        """Coleta códigos de imóveis de todas as páginas"""
        print("🔍 Coletando códigos de TODAS as páginas...")
        
        todos_codigos = []
        pagina_atual = 1
        
        # Primeiro, descobrir quantas páginas existem
        total_paginas = self.descobrir_total_paginas()
        print(f"📋 Total de páginas encontradas: {total_paginas}")
        
        while pagina_atual <= total_paginas:
            print(f"\n📄 Processando página {pagina_atual}/{total_paginas}...")
            
            try:
                # Se não é a primeira página, navegar para ela
                if pagina_atual > 1:
                    if not self.navegar_para_pagina(pagina_atual):
                        print(f"❌ Falha ao navegar para página {pagina_atual}")
                        break
                
                # Aguardar carregamento
                time.sleep(5)
                
                # Salvar HTML para debug (apenas primeira e segunda página)
                if pagina_atual <= 2:
                    with open(f"debug_pagina_{pagina_atual}.html", "w", encoding="utf-8") as f:
                        f.write(self.driver.page_source)
                    print(f"   🔍 HTML da página {pagina_atual} salvo para debug")
                
                # Extrair códigos da página atual
                codigos_pagina = []
                elementos = self.driver.find_elements(By.CSS_SELECTOR, "[onclick*='detalhe_imovel']")
                
                for elemento in elementos:
                    onclick = elemento.get_attribute('onclick')
                    if onclick:
                        match = re.search(r'detalhe_imovel\((\d+)\)', onclick)
                        if match:
                            codigo = match.group(1)
                            if codigo not in todos_codigos:
                                codigos_pagina.append(codigo)
                                todos_codigos.append(codigo)
                
                print(f"   ✅ {len(codigos_pagina)} códigos coletados da página {pagina_atual}")
                print(f"   📊 Total acumulado: {len(todos_codigos)} códigos")
                
                # Debug: mostrar alguns códigos da página atual
                if codigos_pagina:
                    print(f"   🔢 Códigos desta página: {codigos_pagina[:3]}{'...' if len(codigos_pagina) > 3 else ''}")
                
                # Se não encontrou imóveis, pode ser que a página não carregou
                if not codigos_pagina:
                    print(f"   ⚠️ Página {pagina_atual} está vazia")
                    break
                
                pagina_atual += 1
                
            except Exception as e:
                print(f"❌ Erro na página {pagina_atual}: {e}")
                break
        
        print(f"\n🎯 TOTAL DE CÓDIGOS COLETADOS: {len(todos_codigos)}")
        return todos_codigos
    
    def descobrir_total_paginas(self):
        """Descobre quantas páginas existem no elemento de paginação"""
        try:
            # Aguardar elemento de paginação carregar
            time.sleep(3)
            
            # Buscar elemento de paginação
            paginacao_element = self.driver.find_element(By.ID, "paginacao")
            
            # Buscar todos os links de carregaListaImoveis dentro do elemento
            links_pagina = paginacao_element.find_elements(By.XPATH, ".//a[contains(@href, 'carregaListaImoveis')]")
            
            numeros_pagina = []
            for link in links_pagina:
                href = link.get_attribute('href')
                match = re.search(r'carregaListaImoveis\((\d+)\)', href)
                if match:
                    numero = int(match.group(1))
                    numeros_pagina.append(numero)
            
            if numeros_pagina:
                total_paginas = max(numeros_pagina)
                print(f"📋 Páginas encontradas: {sorted(numeros_pagina)}")
                return total_paginas
            else:
                print("⚠️ Nenhuma página encontrada no elemento de paginação")
                return 1
                
        except Exception as e:
            print(f"⚠️ Erro ao descobrir total de páginas: {e}")
            return 1
    
    def navegar_para_pagina(self, numero_pagina):
        """Navega para uma página específica"""
        try:
            # Buscar link para a página específica
            xpath = f"//a[@href='javascript:carregaListaImoveis({numero_pagina});']"
            link_pagina = self.driver.find_element(By.XPATH, xpath)
            
            if link_pagina.is_displayed() and link_pagina.is_enabled():
                print(f"   ➡️ Navegando para página {numero_pagina}...")
                
                # Scroll até o elemento
                self.driver.execute_script("arguments[0].scrollIntoView();", link_pagina)
                time.sleep(1)
                
                # Clicar no link
                link_pagina.click()
                time.sleep(5)  # Aguardar carregamento
                
                print(f"   ✅ Navegou para página {numero_pagina}")
                return True
            else:
                print(f"   ❌ Link para página {numero_pagina} não está disponível")
                return False
                
        except Exception as e:
            print(f"   ❌ Erro ao navegar para página {numero_pagina}: {e}")
            return False
    
    def fechar_selenium(self):
        """Fecha Selenium"""
        if self.driver:
            print("🔐 Fechando Selenium...")
            self.driver.quit()
            print("✅ Selenium fechado")
    
    def processar_todos_imoveis(self, codigos):
        """Processa todos os imóveis usando Selenium para evitar anti-bot"""
        print(f"\n🏃‍♂️ Processando {len(codigos)} imóveis com Selenium...")
        
        for i, codigo in enumerate(codigos):
            print(f"\n📍 [{i+1}/{len(codigos)}] Processando imóvel: {codigo}")
            
            try:
                imovel_data = self.processar_imovel_direto(codigo)
                if imovel_data:
                    self.imoveis_data.append(imovel_data)
                else:
                    print(f"   ⚠️ Dados não obtidos para {codigo}")
                    
            except Exception as e:
                print(f"❌ Erro ao processar imóvel {codigo}: {e}")
                continue
            
            # Pequeno delay entre imóveis para não sobrecarregar
            time.sleep(1)
        
        print(f"\n✅ Processamento concluído: {len(self.imoveis_data)} imóveis processados")
    
    def processar_imovel_direto(self, codigo):
        """Processa um imóvel individual via Selenium (anti-bot protection)"""
        
        url = f"https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnImovel={codigo}"
        
        try:
            # Usar Selenium para evitar proteção anti-bot
            self.driver.get(url)
            
            # Aguardar página carregar
            time.sleep(2)
            
            # Obter HTML processado pelo browser
            html_content = self.driver.page_source
            
            # Verificar erro CO-003
            if "CO-003" in html_content:
                print(f"   ⚠️ Erro CO-003 - acesso restrito")
                return {
                    'numero_imovel': codigo,
                    'url': url,
                    'edital_info': 'CO-003 - Acesso restrito',
                    'arquivos_baixados': []
                }
            
            # Verificar se foi bloqueado pelo anti-bot
            if 'Radware' in html_content or 'Bot Protection' in html_content or len(html_content) < 1000:
                print(f"   ⚠️ Página bloqueada por anti-bot, tentando aguardar...")
                time.sleep(5)
                html_content = self.driver.page_source
                
                # Se ainda estiver bloqueado
                if 'Radware' in html_content or len(html_content) < 1000:
                    print(f"   ❌ Página ainda bloqueada ou inválida")
                    return {
                        'numero_imovel': codigo,
                        'url': url,
                        'edital_info': 'Bloqueado por anti-bot',
                        'arquivos_baixados': []
                    }
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Estrutura básica do imóvel
            imovel_data = {
                'numero_imovel': codigo,
                'url': url,
                'titulo': '',
                'endereco': '',
                'valor_minimo': '',
                'valor_avaliacao': '',
                'tipo_imovel': '',
                'area': '',
                'quartos': '',
                'vagas': '',
                'tipo_de_venda': '',
                'edital_info': '',
                'arquivos_baixados': []
            }
            
            # Extrair dados
            self.extrair_dados_imovel(soup, imovel_data)
            
            # Processar editais com a nova lógica
            self.processar_editais(soup, imovel_data)
            
            endereco_resumo = imovel_data.get('endereco', 'sem endereço')[:30]
            print(f"   ✅ {endereco_resumo}...")
            
            return imovel_data
            
        except Exception as e:
            print(f"   ❌ Erro na URL: {e}")
            return None
    
    def extrair_dados_imovel(self, soup, imovel_data):
        """Extrai dados detalhados do imóvel"""
        
        texto_completo = soup.get_text()
        
        # Endereço (melhorado)
        endereco_patterns = [
            r'((?:RUA|AVENIDA|ESTRADA|ALAMEDA|TRAVESSA|PRAÇA)[^,\n\r]{5,80})',
            r'Endereço[:\s]*([^,\n\r]{10,80})',
            r'Localização[:\s]*([^,\n\r]{10,80})'
        ]
        
        for pattern in endereco_patterns:
            match = re.search(pattern, texto_completo, re.IGNORECASE)
            if match:
                imovel_data['endereco'] = match.group(1).strip()
                break
        
        # Valores financeiros
        valores = re.findall(r'R\$\s*[\d.,]+', texto_completo)
        if len(valores) >= 2:
            imovel_data['valor_minimo'] = valores[0]
            imovel_data['valor_avaliacao'] = valores[1]
        elif valores:
            imovel_data['valor_minimo'] = valores[0]
        
        # Área
        area_patterns = [
            r'(\d+[.,]?\d*)\s*m[²2]',
            r'Área[:\s]*(\d+[.,]?\d*)',
            r'(\d+[.,]?\d*)\s*metros'
        ]
        
        for pattern in area_patterns:
            match = re.search(pattern, texto_completo, re.IGNORECASE)
            if match:
                imovel_data['area'] = match.group(1)
                break
        
        # Quartos
        quartos_patterns = [
            r'(\d+)\s*quarto[s]?',
            r'(\d+)\s*dormitório[s]?',
            r'quartos[:\s]*(\d+)',
            r'dormitórios[:\s]*(\d+)'
        ]
        
        for pattern in quartos_patterns:
            match = re.search(pattern, texto_completo, re.IGNORECASE)
            if match:
                imovel_data['quartos'] = match.group(1)
                break
        
        # Vagas
        vagas_patterns = [
            r'(\d+)\s*vaga[s]?',
            r'(\d+)\s*garagem',
            r'vagas[:\s]*(\d+)',
            r'garagem[:\s]*(\d+)'
        ]
        
        for pattern in vagas_patterns:
            match = re.search(pattern, texto_completo, re.IGNORECASE)
            if match:
                imovel_data['vagas'] = match.group(1)
                break
        
        # Tipo de imóvel
        tipos = [
            ('apartamento', 'Apartamento'),
            ('casa', 'Casa'),
            ('terreno', 'Terreno'),
            ('sala comercial', 'Sala Comercial'),
            ('galpão', 'Galpão'),
            ('loja', 'Loja')
        ]
        
        for busca, tipo in tipos:
            if busca in texto_completo.lower():
                imovel_data['tipo_imovel'] = tipo
                break
        
        # Tipo de venda
        if 'leilão' in texto_completo.lower():
            imovel_data['tipo_de_venda'] = 'Leilão'
        elif 'licitação' in texto_completo.lower():
            imovel_data['tipo_de_venda'] = 'Licitação'
        elif 'venda direta' in texto_completo.lower():
            imovel_data['tipo_de_venda'] = 'Venda Direta'
    
    def processar_editais(self, soup, imovel_data):
        """Busca e baixa editais usando Selenium para evitar anti-bot"""
        
        try:
            # Pegar a URL atual do driver (deve estar na página do imóvel)
            url_imovel = self.driver.current_url
            print(f"   🔍 Processando editais da página: {url_imovel}")
            
            # Aguardar um pouco para garantir que a página carregou
            time.sleep(2)
            
            # Pegar o HTML atual do Selenium (evita anti-bot)
            html_content = self.driver.page_source
            soup_selenium = BeautifulSoup(html_content, 'html.parser')
            
            # Buscar especificamente pelo padrão onclick="javascript:ExibeDoc('/editais/...')"
            links_encontrados = []
            
            # Buscar elementos <a> com onclick que contém ExibeDoc
            for link in soup_selenium.find_all('a', onclick=True):
                onclick = link.get('onclick', '')
                
                # Verificar se é um link de edital válido
                if 'ExibeDoc' in onclick and '/editais/' in onclick:
                    # Extrair o caminho do edital do onclick
                    # Formato: onclick="javascript:ExibeDoc('/editais/EL00570225CPARE.PDF')"
                    import re
                    match = re.search(r"ExibeDoc\('([^']+)'\)", onclick)
                    if match:
                        caminho_edital = match.group(1)
                        # Verificar se é realmente um PDF
                        if caminho_edital.upper().endswith('.PDF'):
                            links_encontrados.append(caminho_edital)
                            print(f"   🔍 Edital encontrado: {caminho_edital}")
            
            # Buscar também por padrão regex no HTML completo como backup
            if not links_encontrados:
                edital_pattern = r"javascript:ExibeDoc\('(/editais/[^']*\.PDF)'\)"
                editais_regex = re.findall(edital_pattern, html_content, re.IGNORECASE)
                links_encontrados.extend(editais_regex)
                if editais_regex:
                    print(f"   🔍 Editais encontrados via regex: {len(editais_regex)}")
            
            # Remover duplicatas
            links_encontrados = list(set(links_encontrados))
            
            if links_encontrados:
                print(f"   📄 Encontrados {len(links_encontrados)} editais válidos")
                
                for i, caminho_edital in enumerate(links_encontrados):
                    try:
                        self.baixar_edital_real(caminho_edital, imovel_data, i)
                    except Exception as e:
                        print(f"   ⚠️ Erro ao baixar edital {i+1}: {e}")
                        continue
                
                imovel_data['edital_info'] = 'Baixado'
                imovel_data['total_editais'] = len(links_encontrados)
            else:
                print(f"   📄 Nenhum edital válido encontrado")
                imovel_data['edital_info'] = 'Não encontrado'
                imovel_data['total_editais'] = 0
                
        except Exception as e:
            print(f"   ❌ Erro ao processar editais: {e}")
            imovel_data['edital_info'] = f'Erro: {e}'
            imovel_data['total_editais'] = 0
    
    def baixar_edital_real(self, caminho_edital, imovel_data, index):
        """Baixa arquivo de edital real verificando se é PDF válido"""
        
        # Construir URL completa
        url = 'https://venda-imoveis.caixa.gov.br' + caminho_edital
        
        try:
            # Fazer request com headers apropriados
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/pdf,application/octet-stream,*/*',
                'Referer': 'https://venda-imoveis.caixa.gov.br/'
            }
            
            response = requests.get(url, stream=True, timeout=30, headers=headers)
            response.raise_for_status()
            
            # Verificar Content-Type
            content_type = response.headers.get('Content-Type', '').lower()
            print(f"   🔍 Content-Type: {content_type}")
            
            # Verificar se é realmente um PDF
            if 'application/pdf' not in content_type and 'application/octet-stream' not in content_type:
                print(f"   ⚠️ Arquivo não é PDF válido (Content-Type: {content_type})")
                return
            
            # Obter o nome do arquivo real do caminho
            nome_original = caminho_edital.split('/')[-1]
            
            # Nome do arquivo com timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nome_arquivo = f"edital_{imovel_data['numero_imovel']}_{timestamp}_{index}_{nome_original}"
            
            # Caminho no diretório (se não houver cidade definida, usa diretório padrão)
            if self.diretorio_cidade:
                diretorio_base = self.diretorio_cidade
            else:
                diretorio_base = "teste_editais"
                os.makedirs(diretorio_base, exist_ok=True)
                
            # Criar diretório de editais se não existir
            dir_editais = os.path.join(diretorio_base, "editais")
            os.makedirs(dir_editais, exist_ok=True)
            
            caminho = os.path.join(dir_editais, nome_arquivo)
            
            # Baixar e verificar se começa com assinatura PDF
            content = response.content
            
            # Verificar assinatura de arquivo PDF (%PDF)
            if not content.startswith(b'%PDF'):
                print(f"   ⚠️ Arquivo não tem assinatura PDF válida")
                # Salvar como HTML para debug se necessário
                if len(content) < 10000:  # Se for pequeno, pode ser uma página de erro
                    print(f"   📄 Conteúdo muito pequeno ({len(content)} bytes), possivelmente erro")
                    return
            
            # Salvar arquivo
            with open(caminho, 'wb') as f:
                f.write(content)
            
            # Verificar tamanho do arquivo salvo
            tamanho = os.path.getsize(caminho)
            print(f"   📥 {nome_arquivo} ({tamanho:,} bytes)")
            
            # Registrar no imovel_data
            if 'arquivos_baixados' not in imovel_data:
                imovel_data['arquivos_baixados'] = []
                
            imovel_data['arquivos_baixados'].append({
                'arquivo': nome_arquivo,
                'url_original': url,
                'caminho_edital': caminho_edital,
                'content_type': content_type,
                'tamanho_bytes': tamanho,
                'timestamp': timestamp
            })
            
        except Exception as e:
            print(f"   ❌ Erro ao baixar edital de {url}: {e}")

    def baixar_edital(self, href, imovel_data, index):
        """Método legado - mantido para compatibilidade"""
        return self.baixar_edital_real(href, imovel_data, index)
    
    def salvar_resultados(self):
        """Salva resultados no diretório da cidade"""
        
        timestamp = datetime.now().strftime("%Y-%m-%d")
        nome_arquivo = f"imoveis_{self.cidade.lower()}_{timestamp}.json"
        caminho = os.path.join(self.diretorio_cidade, nome_arquivo)
        
        with open(caminho, 'w', encoding='utf-8') as f:
            json.dump(self.imoveis_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Resultados salvos em: {caminho}")
        
        # Estatísticas finais melhoradas
        total = len(self.imoveis_data)
        com_edital = sum(1 for item in self.imoveis_data if item.get('edital_info') == 'Baixado')
        sem_edital = sum(1 for item in self.imoveis_data if item.get('edital_info') in ['Não encontrado', 'CO-003 - Acesso restrito'])
        
        # Contar arquivos realmente baixados
        arquivos_validos = 0
        total_bytes = 0
        for item in self.imoveis_data:
            arquivos_item = item.get('arquivos_baixados', [])
            arquivos_validos += len(arquivos_item)
            for arquivo in arquivos_item:
                total_bytes += arquivo.get('tamanho_bytes', 0)
        
        # Estatísticas por tipo de imóvel
        tipos = {}
        for item in self.imoveis_data:
            tipo = item.get('tipo_imovel', 'Não identificado')
            tipos[tipo] = tipos.get(tipo, 0) + 1
        
        print(f"\n📊 ESTATÍSTICAS FINAIS:")
        print(f"🏠 Total de imóveis coletados: {total}")
        print(f"📄 Imóveis com editais baixados: {com_edital}")
        print(f"❌ Imóveis sem editais: {sem_edital}")
        print(f"📁 Total de arquivos PDF válidos: {arquivos_validos}")
        print(f"💾 Tamanho total baixado: {total_bytes / (1024*1024):.1f} MB")
        
        print(f"\n🏗️ TIPOS DE IMÓVEIS:")
        for tipo, quantidade in tipos.items():
            print(f"   {tipo}: {quantidade}")
        
        return caminho
        print(f"📁 Total de arquivos baixados: {arquivos}")
        
        # Análise por tipo
        tipos = {}
        for item in self.imoveis_data:
            tipo = item.get('tipo_imovel', 'Não identificado')
            tipos[tipo] = tipos.get(tipo, 0) + 1
        
        print(f"\n🏗️ TIPOS DE IMÓVEIS:")
        for tipo, qty in tipos.items():
            print(f"   {tipo}: {qty}")
    
    def executar(self):
        """Executa processo completo"""
        try:
            print(f"🚀 Iniciando coleta completa para {self.cidade}")
            
            # Criar estrutura de diretórios
            self.criar_estrutura_diretorios()
            
            # Configurar Selenium
            if not self.configurar_selenium():
                return False
            
            # Acessar site e filtrar
            if not self.acessar_site_e_filtrar():
                return False
            
            # Coletar todos os códigos (com paginação)
            codigos = self.coletar_todos_codigos()
            
            if not codigos:
                print("❌ Nenhum código coletado")
                self.fechar_selenium()
                return False
            
            # Processar todos os imóveis
            self.processar_todos_imoveis(codigos)
            
            # Fechar Selenium após processamento
            self.fechar_selenium()
            
            # Salvar resultados
            self.salvar_resultados()
            
            return True
            
        except Exception as e:
            print(f"❌ Erro na execução: {e}")
            return False

def main():
    parser = argparse.ArgumentParser(
        description='🏠 Coletor Completo de Imóveis da Caixa Econômica Federal',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python main_final.py                    # Usa cidade padrão (COTIA)
  python main_final.py --cidade SOROCABA  # Coleta imóveis de Sorocaba
  python main_final.py --cidade "SAO PAULO"  # Coleta imóveis de São Paulo

Funcionalidades:
  ✅ Navegação automática por todas as páginas
  ✅ Download automático de editais em PDF
  ✅ Organização por diretórios de cidade
  ✅ Sistema híbrido (Selenium + Requests)
  ✅ Detecção inteligente de paginação

Dados coletados:
  - Código, título e endereço completo
  - Valores mínimo e de avaliação
  - Tipo de imóvel e número de quartos
  - Links diretos e editais em PDF
        """
    )
    
    parser.add_argument(
        '--cidade', 
        default='COTIA',
        help='Nome da cidade para busca (padrão: COTIA). Ex: SOROCABA, "SAO PAULO", CAMPINAS'
    )
    
    args = parser.parse_args()
    
    print("🏠 COLETA COMPLETA DE IMÓVEIS CAIXA")
    print("="*60)
    
    scraper = ImoveisCaixaCompleto(args.cidade)
    sucesso = scraper.executar()
    
    if sucesso:
        print("\n🎉 Coleta completa finalizada com sucesso!")
    else:
        print("\n❌ Coleta completa falhou")
    
    print("="*60)

if __name__ == "__main__":
    main()
