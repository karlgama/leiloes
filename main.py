import scrapy
import re
import sys
import argparse
from datetime import datetime
from scrapy.crawler import CrawlerProcess


# Item para armazenar os dados de cada imóvel
class ImovelItem(scrapy.Item):
    tipo_de_venda = scrapy.Field()
    titulo = scrapy.Field()
    valor_minimo = scrapy.Field()
    valor_avaliacao = scrapy.Field()
    tipo_imovel = scrapy.Field()  # Casa, Apartamento, Sala, etc.
    area = scrapy.Field()  # Área em m²
    quartos = scrapy.Field()  # Número de quartos
    vagas = scrapy.Field()  # Vagas na garagem
    numero_imovel = scrapy.Field()
    endereco = scrapy.Field()
    link_edital = scrapy.Field()
    link_detalhes = scrapy.Field()
    edital_info = scrapy.Field()  # Informações sobre edital baixado
    arquivos_baixados = scrapy.Field()  # Lista de arquivos baixados


# O Spider principal
class ImoveisCaixaSpider(scrapy.Spider):
    name = 'imoveis_caixa'

    # URLs dos endpoints
    api_busca_url = 'https://venda-imoveis.caixa.gov.br/sistema/carregaPesquisaImoveis.asp'
    api_lista_url = 'https://venda-imoveis.caixa.gov.br/sistema/carregaListaImoveis.asp'
    api_cidades_url = 'https://venda-imoveis.caixa.gov.br/sistema/carregaListaCidades.asp'

    def __init__(self, cidade_nome=None, *args, **kwargs):
        super(ImoveisCaixaSpider, self).__init__(*args, **kwargs)
        self.cidade_nome = cidade_nome or 'COTIA'  # Default para Cotia
        self.cidade_codigo = None

    def parse_tipo_e_quartos(self, texto):
        """
        Analisa o texto tipo_e_quartos e separa as informações.
        Exemplo: "Apartamento - 40,32 m2 - Venda Online" ou "Casa - 74,2 m2, 2 quarto(s), 2 vaga(s) na garagem - Leilão SFI"
        """
        resultado = {
            'tipo_imovel': None,
            'area': None,
            'quartos': None,
            'vagas': None
        }
        
        if not texto:
            return resultado
            
        # Separar por " - " primeiro
        partes = texto.split(' - ')
        
        # Primeira parte sempre é o tipo do imóvel
        if len(partes) > 0:
            resultado['tipo_imovel'] = partes[0].strip()
        
        # Procurar por informações nas partes restantes
        texto_completo = ' '.join(partes[1:]) if len(partes) > 1 else ''
        
        # Extrair área (padrão: número,número m2 ou número.número m2)
        import re
        area_match = re.search(r'(\d+[,.]?\d*)\s*m2', texto_completo)
        if area_match:
            resultado['area'] = area_match.group(1).replace(',', '.')
        
        # Extrair quartos
        quartos_match = re.search(r'(\d+)\s*quarto\(s\)', texto_completo)
        if quartos_match:
            resultado['quartos'] = quartos_match.group(1)
        
        # Extrair vagas
        vagas_match = re.search(r'(\d+)\s*vaga\(s\)', texto_completo)
        if vagas_match:
            resultado['vagas'] = vagas_match.group(1)
            
        return resultado

    def buscar_edital_com_selenium(self, numero_imovel):
        """
        Usa Selenium para buscar editais quando o método tradicional falha
        """
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC
            import time
            
            self.logger.info(f"🤖 Iniciando busca com Selenium para {numero_imovel}")
            
            # Configurar Chrome
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Executar sem interface gráfica
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            # Configurar download
            prefs = {
                "download.default_directory": os.path.join(os.getcwd(), "editais"),
                "download.prompt_for_download": False,
            }
            chrome_options.add_experimental_option("prefs", prefs)
            
            driver = webdriver.Chrome(options=chrome_options)
            
            try:
                # Acessar site da Caixa
                driver.get("https://venda-imoveis.caixa.gov.br/sistema/index.asp")
                time.sleep(3)
                
                # Procurar pelo número do imóvel
                page_source = driver.page_source
                
                if numero_imovel in page_source:
                    self.logger.info(f"✅ Imóvel {numero_imovel} encontrado!")
                    
                    # Procurar links de edital
                    editais = driver.find_elements(By.XPATH, "//a[contains(@href, 'edital') or contains(@href, '.pdf')]")
                    
                    arquivos_baixados = []
                    for edital in editais[:2]:  # Máximo 2 tentativas
                        try:
                            driver.execute_script("arguments[0].click();", edital)
                            time.sleep(5)
                            
                            # Verificar se baixou
                            pasta_editais = os.path.join(os.getcwd(), "editais")
                            if os.path.exists(pasta_editais):
                                arquivos = [f for f in os.listdir(pasta_editais) if f.endswith('.pdf')]
                                if arquivos:
                                    novo_arquivo = arquivos[-1]
                                    self.logger.info(f"✅ PDF baixado via Selenium: {novo_arquivo}")
                                    arquivos_baixados.append(novo_arquivo)
                                    break
                        except:
                            continue
                    
                    return arquivos_baixados
                else:
                    self.logger.warning(f"❌ Imóvel {numero_imovel} não encontrado via Selenium")
                    return []
                    
            finally:
                driver.quit()
                
        except ImportError:
            self.logger.error("❌ Selenium não instalado. Use: pip install selenium")
            return []
        except Exception as e:
            self.logger.error(f"❌ Erro no Selenium: {e}")
            return []

    def baixar_pdf(self, url_pdf, nome_arquivo):
        """
        Baixa um arquivo PDF e salva no diretório atual - versão melhorada
        """
        import requests
        import os
        from datetime import datetime
        
        try:
            # Fazer request para baixar o PDF
            response = requests.get(url_pdf, stream=True, timeout=30)
            response.raise_for_status()
            
            # Verificar se realmente é um PDF válido
            if len(response.content) < 1000:
                self.logger.warning(f"Arquivo muito pequeno ({len(response.content)} bytes) em {url_pdf}")
                return None
                
            # Verificar cabeçalho PDF
            if not response.content.startswith(b'%PDF'):
                self.logger.warning(f"Arquivo não é um PDF válido em {url_pdf}")
                return None
            
            # Criar diretório se não existir
            os.makedirs('editais', exist_ok=True)
            
            # Salvar o arquivo
            caminho_arquivo = os.path.join('editais', nome_arquivo)
            with open(caminho_arquivo, 'wb') as f:
                f.write(response.content)
            
            self.logger.info(f"✓ PDF válido baixado: {caminho_arquivo} ({len(response.content)} bytes)")
            return caminho_arquivo
            
        except Exception as e:
            self.logger.error(f"Erro ao baixar PDF {url_pdf}: {e}")
            return None

    # Headers para simular a requisição de um navegador
    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Origin': 'https://venda-imoveis.caixa.gov.br',
        'Referer': 'https://venda-imoveis.caixa.gov.br/sistema/busca-imovel.asp',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'X-Requested-With': 'XMLHttpRequest',
        'Connection': 'keep-alive',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin'
    }

    def handle_detalhes_error(self, failure):
        """Trata erros ao acessar detalhes do imóvel e tenta URLs alternativas"""
        meta = failure.request.meta
        item = meta['item']
        codigo = meta['codigo']
        urls_restantes = meta.get('urls_restantes', [])
        url_atual = meta['url_atual']
        
        self.logger.warning(f"Erro ao acessar {url_atual} para código {codigo}: {failure.value}")
        
        if urls_restantes:
            # Tentar próxima URL
            proxima_url = urls_restantes[0]
            urls_restantes = urls_restantes[1:]
            
            self.logger.info(f"Tentando URL alternativa: {proxima_url}")
            
            return scrapy.Request(
                url=proxima_url,
                headers=self.headers,
                callback=self.parse_detalhes,
                meta={
                    'item': item,
                    'codigo': codigo,
                    'urls_restantes': urls_restantes,
                    'url_atual': proxima_url
                },
                dont_filter=True,
                errback=self.handle_detalhes_error
            )
        else:
            # Todas as URLs falharam, salvar item sem detalhes
            self.logger.error(f"Todas as URLs falharam para código {codigo}")
            item['edital_info'] = "Erro: Não foi possível acessar detalhes"
            item['arquivos_baixados'] = []
            return item

    async def start(self):
        # Primeiro vamos buscar o código da cidade
        self.logger.info(f"Buscando código para a cidade: {self.cidade_nome}")
        
        yield scrapy.FormRequest(
            url=self.api_cidades_url,
            headers={
                'Accept': '*/*',
                'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'Origin': 'https://venda-imoveis.caixa.gov.br',
                'Referer': 'https://venda-imoveis.caixa.gov.br/sistema/busca-imovel.asp',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
                'X-Requested-With': 'XMLHttpRequest'
            },
            formdata={
                'cmb_estado': 'SP',
                'cmb_cidade': '9859',  # Código de SP como base
                'cmb_tp_venda': '',
                'cmb_tp_imovel': 'Selecione',
                'cmb_area_util': 'Selecione',
                'cmb_faixa_vlr': 'Selecione',
                'cmb_quartos': 'Selecione',
                'cmb_vg_garagem': 'Selecione',
                'strValorSimulador': '',
                'strAceitaFGTS': '',
                'strAceitaFinanciamento': ''
            },
            callback=self.parse_cidades,
            errback=self.handle_error
        )

    def parse_cidades(self, response):
        self.logger.info(f"Status code da busca de cidades: {response.status}")
        
        if response.status != 200:
            self.logger.error(f"Erro ao buscar cidades: {response.status}")
            return
        
        # Procurar o código da cidade na resposta
        cidade_encontrada = False
        
        # A resposta vem toda em uma linha, então vamos usar split por <br> ou regex diretamente
        todas_cidades = re.findall(r"<option value='(\d+)'>([^<]+)<br>", response.text)
        
        self.logger.info(f"Total de cidades encontradas: {len(todas_cidades)}")
        
        for codigo, nome_cidade in todas_cidades:
            nome_cidade = nome_cidade.strip()
            
            # Comparação exata do nome da cidade (case insensitive)
            if nome_cidade.upper() == self.cidade_nome.upper():
                self.cidade_codigo = codigo
                self.logger.info(f"MATCH! Cidade encontrada: {nome_cidade} (Código: {self.cidade_codigo})")
                cidade_encontrada = True
                break
        
        if not cidade_encontrada:
            self.logger.error(f"Cidade '{self.cidade_nome}' não encontrada!")
            self.logger.info("Cidades disponíveis que contém o termo buscado:")
            cidades_similares = []
            
            for codigo, nome_cidade in todas_cidades:
                nome_cidade = nome_cidade.strip()
                if codigo != '' and self.cidade_nome.upper() in nome_cidade.upper():
                    cidades_similares.append((nome_cidade, codigo))
            
            if cidades_similares:
                for nome, codigo in cidades_similares:
                    self.logger.info(f"  {nome} (Código: {codigo})")
            else:
                self.logger.info("Nenhuma cidade similar encontrada. Use --listar-cidades para ver todas as opções.")
            return
        
        # Agora acessar a página inicial para estabelecer sessão
        initial_url = 'https://venda-imoveis.caixa.gov.br/sistema/busca-imovel.asp'
        yield scrapy.Request(
            url=initial_url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            },
            callback=self.start_search,
            errback=self.handle_error
        )

    def start_search(self, response):
        self.logger.info(f"Página inicial carregada com status: {response.status}")
        
        # Agora fazemos a primeira requisição de busca com a cidade dinâmica
        form_data_busca = {
            'hdn_estado': 'SP',
            'hdn_cidade': self.cidade_codigo,  # Código dinâmico da cidade
            'hdn_bairro': '',
            'hdn_tp_venda': '',
            'hdn_tp_imovel': 'Selecione',
            'hdn_area_util': 'Selecione',
            'hdn_faixa_vlr': 'Selecione',
            'hdn_quartos': 'Selecione',
            'hdn_vg_garagem': 'Selecione',
            'strValorSimulador': '',
            'strAceitaFGTS': '',
            'strAceitaFinanciamento': ''
        }

        self.logger.info(f"Buscando imóveis para {self.cidade_nome} (código: {self.cidade_codigo})")

        yield scrapy.FormRequest(
            url=self.api_busca_url,
            headers=self.headers,
            formdata=form_data_busca,
            callback=self.parse_codigos,
            errback=self.handle_error
        )

    def parse_codigos(self, response):
        self.logger.info(f"Status code da primeira requisição: {response.status}")
        self.logger.info(f"URL da primeira requisição: {response.url}")
        
        if response.status != 200:
            self.logger.error(f"Erro na primeira requisição: {response.status}")
            return
        
        # Encontra todos os campos ocultos que contêm os códigos dos imóveis
        codigos_imoveis_raw = response.css('input[id^="hdnImov"]::attr(value)').getall()
        
        self.logger.info(f"Códigos encontrados: {len(codigos_imoveis_raw)}")
        self.logger.info(f"Códigos individuais: {codigos_imoveis_raw}")
        
        if not codigos_imoveis_raw:
            self.logger.warning("Nenhum código de imóvel foi encontrado")
            # Vamos tentar salvar o HTML para debug
            with open('debug_response.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            self.logger.info("HTML da resposta salvo em debug_response.html")
            return

        # Agora vamos processar todos os grupos de códigos
        for i, grupo_codigos in enumerate(codigos_imoveis_raw):
            self.logger.info(f"Processando grupo {i+1}/{len(codigos_imoveis_raw)}: {grupo_codigos[:100]}...")

            if grupo_codigos:
                form_data_lista = {
                    'hdnImov': grupo_codigos
                }

                yield scrapy.FormRequest(
                    url=self.api_lista_url,
                    headers=self.headers,
                    formdata=form_data_lista,
                    callback=self.parse_imoveis,
                    errback=self.handle_error,
                    meta={'grupo': i+1}  # Para tracking
                )

    def handle_error(self, failure):
        self.logger.error(f"Erro na requisição: {failure}")
        self.logger.error(f"URL que causou erro: {failure.request.url}")
        if hasattr(failure.value, 'response'):
            self.logger.error(f"Status code: {failure.value.response.status}")
            self.logger.error(f"Response body: {failure.value.response.text[:500]}")

    def parse_imoveis(self, response):
        grupo = response.meta.get('grupo', 'N/A')
        self.logger.info(f"Status code da segunda requisição (Grupo {grupo}): {response.status}")
        self.logger.info(f"URL da segunda requisição: {response.url}")
        
        if response.status != 200:
            self.logger.error(f"Erro na segunda requisição (Grupo {grupo}): {response.status}")
            return
        
        imoveis = response.css('ul.control-group.no-bullets li.group-block-item')
        self.logger.info(f"Número de imóveis encontrados (Grupo {grupo}): {len(imoveis)}")
        
        if not imoveis:
            self.logger.warning(f"Nenhum imóvel foi encontrado na página (Grupo {grupo})")
            # Vamos salvar o HTML para debug
            with open(f'debug_imoveis_response_grupo_{grupo}.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            self.logger.info(f"HTML da resposta salvo em debug_imoveis_response_grupo_{grupo}.html")
            return

        for imovel in imoveis:
            item = ImovelItem()

            # Capturar tipo de venda (Leilão Único, Licitação Aberta, etc.)
            tipo_venda_elem = imovel.css('div.control-span-12_12 span strong::text').get()
            if not tipo_venda_elem:
                # Tentar seletor alternativo
                tipo_venda_elem = imovel.css('span.control-span-12_12 span strong::text').get()
            if not tipo_venda_elem:
                # Outro seletor alternativo
                tipo_venda_elem = imovel.css('div[style*="padding-left:15px"] span strong::text').get()
            
            if tipo_venda_elem:
                item['tipo_de_venda'] = tipo_venda_elem.strip()
            else:
                # Se não encontrar, tentar capturar qualquer strong dentro do bloco
                strong_texts = imovel.css('strong::text').getall()
                for text in strong_texts:
                    text_clean = text.strip()
                    # Verificar se parece com tipo de venda
                    if any(palavra in text_clean.lower() for palavra in ['leilão', 'licitação', 'venda', 'compra']):
                        item['tipo_de_venda'] = text_clean
                        break

            titulo_valor_elem = imovel.css('div.control-item a strong font::text').get()
            if titulo_valor_elem and '|' in titulo_valor_elem:
                partes = titulo_valor_elem.split('|')
                item['titulo'] = partes[0].strip()
                item['valor_minimo'] = partes[1].strip()
            else:
                titulo_elem = imovel.css('div.control-item a font::text').get()
                if titulo_elem:
                    item['titulo'] = titulo_elem.strip()
                else:
                    # Tentar outros seletores para o título
                    titulo_alt = imovel.css('div.control-item a::text').get()
                    if titulo_alt:
                        item['titulo'] = titulo_alt.strip()
                
                valor_min_elem = imovel.css('div.control-item b::text').get()
                if valor_min_elem:
                    item['valor_minimo'] = valor_min_elem.strip()

            valor_avaliacao_elem = imovel.css('font:contains("Valor de avaliação")::text').get()
            if valor_avaliacao_elem:
                item['valor_avaliacao'] = valor_avaliacao_elem.replace('Valor de avaliação:', '').strip()

            infos_gerais = imovel.css('li.form-row:nth-child(2) font::text').getall()
            tipo_e_quartos_texto = None
            
            if len(infos_gerais) >= 2:
                tipo_e_quartos_texto = infos_gerais[0].strip()
                item['numero_imovel'] = infos_gerais[1].replace('Número do imóvel:', '').strip()
                if len(infos_gerais) > 2:
                    item['endereco'] = infos_gerais[2].strip()
            else:
                # Tentar seletores alternativos
                tipo_elem = imovel.css('font::text').getall()
                for texto in tipo_elem:
                    if 'quarto' in texto.lower() or 'casa' in texto.lower() or 'apartamento' in texto.lower():
                        tipo_e_quartos_texto = texto.strip()
                        break
                
                numero_elem = imovel.css('font:contains("Número do imóvel")::text').get()
                if numero_elem:
                    item['numero_imovel'] = numero_elem.replace('Número do imóvel:', '').strip()

            # Analisar e separar as informações do tipo_e_quartos
            if tipo_e_quartos_texto:
                info_separada = self.parse_tipo_e_quartos(tipo_e_quartos_texto)
                item['tipo_imovel'] = info_separada['tipo_imovel']
                item['area'] = info_separada['area']
                item['quartos'] = info_separada['quartos']
                item['vagas'] = info_separada['vagas']
                
                # Se ainda não encontrou tipo_de_venda, extrair do texto original
                if 'tipo_de_venda' not in item:
                    if 'Venda Direta Online' in tipo_e_quartos_texto:
                        item['tipo_de_venda'] = 'Venda Direta Online'
                    elif 'Venda Online' in tipo_e_quartos_texto:
                        item['tipo_de_venda'] = 'Venda Online'
                    elif 'Compra Direta' in tipo_e_quartos_texto:
                        item['tipo_de_venda'] = 'Compra Direta'

            link_detalhes_onclick = imovel.css('a:contains("Detalhes do imóvel")::attr(onclick)').get()
            self.logger.info(f"Link detalhes onclick encontrado: {link_detalhes_onclick}")

            if link_detalhes_onclick:
                match = re.search(r'detalhe_imovel\((\d+)\)', link_detalhes_onclick)
                if match:
                    codigo = match.group(1)
                    
                    # Lista de URLs possíveis para tentar acessar os detalhes
                    urls_possiveis = [
                        f'https://venda-imoveis.caixa.gov.br/sistema/detalhesImovel.asp?hdnNuImovel={codigo}',
                        f'https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnOrigem=busca&hdnNumImovel={codigo}',
                        f'https://venda-imoveis.caixa.gov.br/sistema/detalhes.asp?codigo={codigo}',
                        f'https://venda-imoveis.caixa.gov.br/sistema/imovel.asp?id={codigo}'
                    ]
                    
                    item['link_detalhes'] = urls_possiveis[0]  # Usar a primeira como referência
                    self.logger.info(f"Fazendo requisição para detalhes com código: {codigo}")

                    # Headers específicos para evitar erro CO-003
                    detalhes_headers = self.headers.copy()
                    detalhes_headers.update({
                        'Referer': response.url,
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                        'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
                        'Cache-Control': 'no-cache',
                        'Pragma': 'no-cache'
                    })

                    # Tentar a primeira URL
                    yield scrapy.Request(
                        url=urls_possiveis[0],
                        headers=detalhes_headers,
                        callback=self.parse_detalhes,
                        meta={
                            'item': item,
                            'codigo': codigo,
                            'urls_restantes': urls_possiveis[1:],
                            'url_atual': urls_possiveis[0]
                        },
                        dont_filter=True,
                        errback=self.handle_detalhes_error
                    )
                else:
                    # Se não conseguiu extrair o código, salvar item sem detalhes
                    self.logger.warning(f"Não foi possível extrair código do onclick: {link_detalhes_onclick}")
                    item['edital_info'] = None
                    item['arquivos_baixados'] = []
                    yield item
            else:
                # Se não tem link de detalhes, salvar item sem detalhes
                self.logger.warning("Não foi encontrado link de detalhes")
                item['edital_info'] = None
                item['arquivos_baixados'] = []
                yield item

    def parse_detalhes(self, response):
        item = response.meta['item']
        self.logger.info(f"Processando detalhes para: {response.url} - Status: {response.status}")
        
        # Verificar se houve erro CO-003 ou similar
        if "Ocorreu um erro durante o processamento" in response.text or "CO-003" in response.text:
            self.logger.error(f"Erro CO-003 detectado para item {item.get('numero_imovel', 'desconhecido')}")
            
            # Se CO-003, usar método de fallback para leilões
            numero_imovel = item.get('numero_imovel', '')
            tipo_venda = item.get('tipo_de_venda', '')
            
            if 'Leilão' in tipo_venda and numero_imovel:
                # Tentar Selenium como último recurso
                self.logger.info(f"🤖 Tentando Selenium para leilão {numero_imovel}")
                arquivos_selenium = self.buscar_edital_com_selenium(numero_imovel)
                
                if arquivos_selenium:
                    item['edital_info'] = f"✅ Edital baixado via Selenium: {', '.join(arquivos_selenium)}"
                    item['arquivos_baixados'] = arquivos_selenium
                else:
                    item['edital_info'] = f"Leilão identificado - Edital pode estar em: https://www.caixa.gov.br/leiloes (buscar por {numero_imovel})"
                    item['arquivos_baixados'] = []
            else:
                item['edital_info'] = "CO-003 - Sem editais disponíveis"
                item['arquivos_baixados'] = []
            
            yield item
            return
        
        # Se chegou aqui, a página carregou corretamente - procurar por links de edital
        self.logger.info(f"Página de detalhes carregada com sucesso para {item.get('numero_imovel', 'desconhecido')}")
        
        # Procurar por links de edital na página
        editais_encontrados = []
        
        # Padrões de busca para links de edital
        padroes_edital = [
            'a[href*="edital"]',  # Links que contenham "edital" na URL
            'a[href*=".pdf"]',    # Links para arquivos PDF
            'a:contains("Edital")',  # Links com texto "Edital"
            'a:contains("PDF")',     # Links com texto "PDF"
            'a:contains("Baixar")',  # Links com texto "Baixar"
            'a:contains("Download")', # Links com texto "Download"
            'a[href*="download"]',   # Links que contenham "download"
            'a[href*="anexo"]',      # Links que contenham "anexo"
        ]
        
        for padrao in padroes_edital:
            links = response.css(padrao)
            for link in links:
                href = link.css('::attr(href)').get()
                texto = link.css('::text').get()
                if href:
                    # Garantir que é URL completa
                    if href.startswith('/'):
                        href = f"https://venda-imoveis.caixa.gov.br{href}"
                    elif not href.startswith('http'):
                        href = f"https://venda-imoveis.caixa.gov.br/sistema/{href}"
                    
                    editais_encontrados.append({
                        'url': href,
                        'texto': texto.strip() if texto else 'Sem texto',
                        'padrao': padrao
                    })
                    self.logger.info(f"Link de edital encontrado: {href} (texto: '{texto}', padrão: {padrao})")
        
        # Se encontrou links de edital, tentar baixar
        if editais_encontrados:
            numero_imovel = item.get('numero_imovel', 'sem_numero')
            arquivos_baixados = []
            
            for i, edital in enumerate(editais_encontrados):
                nome_arquivo = f"edital_{numero_imovel}_{i+1}.pdf"
                self.logger.info(f"Tentando baixar edital: {edital['url']}")
                arquivo_baixado = self.baixar_pdf(edital['url'], nome_arquivo)
                if arquivo_baixado:
                    arquivos_baixados.append(arquivo_baixado)
            
            if arquivos_baixados:
                item['edital_info'] = f"✓ {len(arquivos_baixados)} edital(is) baixado(s): {', '.join(arquivos_baixados)}"
                item['arquivos_baixados'] = arquivos_baixados
            else:
                item['edital_info'] = f"Links de edital encontrados ({len(editais_encontrados)}) mas downloads falharam"
                item['arquivos_baixados'] = []
        else:
            # Não encontrou links de edital na página
            tipo_venda = item.get('tipo_de_venda', '')
            if 'Leilão' in tipo_venda:
                item['edital_info'] = "Leilão - Nenhum link de edital encontrado na página de detalhes"
            else:
                item['edital_info'] = "Sem links de edital disponíveis"
            item['arquivos_baixados'] = []
        
        yield item
        if response.status != 200:
            self.logger.error(f"Status HTTP não é 200: {response.status}")
            item['edital_info'] = f"Erro HTTP: {response.status}"
            item['arquivos_baixados'] = []
            yield item
            return
        
        # Inicializar listas para informações de editais
        item['edital_info'] = None
        item['arquivos_baixados'] = []

        # Log do conteúdo da página para debug (primeiros 500 caracteres)
        self.logger.debug(f"Conteúdo da página (início): {response.text[:500]}")

        # Buscar link de edital com múltiplos seletores
        edital_link_onclick = response.css('a:contains("Baixar edital e anexos")::attr(onclick)').get()
        
        if not edital_link_onclick:
            # Tentar outros textos possíveis
            edital_link_onclick = response.css('a:contains("Baixar edital")::attr(onclick)').get()
        
        if not edital_link_onclick:
            # Tentar outros textos em português
            edital_link_onclick = response.css('a:contains("edital")::attr(onclick), a:contains("Edital")::attr(onclick)').get()
        
        if not edital_link_onclick:
            # Tentar por href direto para PDFs
            edital_link_href = response.css('a[href*=".pdf"]::attr(href)').get()
            if edital_link_href:
                self.logger.info(f"Link edital via href encontrado: {edital_link_href}")
                # Converter href para onclick se necessário
                edital_link_onclick = f"window.open('{edital_link_href}')"
        
        if not edital_link_onclick:
            # Procurar por qualquer link que contenha "leilao", "leilão", "anexo"
            edital_link_onclick = response.css('a:contains("leilao")::attr(onclick), a:contains("leilão")::attr(onclick), a:contains("anexo")::attr(onclick), a:contains("Anexo")::attr(onclick)').get()
        
        # Log detalhado de busca por editais
        all_links_text = response.css('a::text').getall()
        self.logger.info(f"Todos os links encontrados na página: {[link.strip() for link in all_links_text if link.strip()]}")
        
        self.logger.info(f"Link edital onclick encontrado: {edital_link_onclick}")

        if edital_link_onclick:
            match = re.search(r"ExibeDoc\('(.+?)'\)", edital_link_onclick)
            if match:
                caminho_pdf = match.group(1)
                url_completa_pdf = f'https://venda-imoveis.caixa.gov.br{caminho_pdf}'
                item['link_edital'] = url_completa_pdf
                self.logger.info(f"URL do PDF encontrada: {url_completa_pdf}")
                
                # Extrair informações sobre a data de publicação do edital
                data_publicacao = response.css('span:contains("Edital publicado em:")').get()
                if data_publicacao:
                    # Extrair apenas o texto da data
                    import re
                    match_data = re.search(r'(\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2})', data_publicacao)
                    if match_data:
                        item['edital_info'] = {
                            'data_publicacao': match_data.group(1),
                            'url': url_completa_pdf
                        }
                        self.logger.info(f"Data de publicação encontrada: {match_data.group(1)}")
                
                # Gerar nome do arquivo baseado na cidade e número do imóvel
                numero_imovel_limpo = item.get('numero_imovel', 'sem_numero').replace('-', '_').replace(' ', '_')
                cidade_limpa = self.cidade_nome.lower().replace(' ', '_')
                nome_arquivo = f"{cidade_limpa}_{numero_imovel_limpo}_edital.pdf"
                
                # Baixar o PDF
                self.logger.info(f"Baixando edital: {url_completa_pdf}")
                caminho_baixado = self.baixar_pdf(url_completa_pdf, nome_arquivo)
                
                if caminho_baixado:
                    item['arquivos_baixados'].append({
                        'tipo': 'edital',
                        'arquivo_local': caminho_baixado,
                        'url_original': url_completa_pdf,
                        'nome_arquivo': nome_arquivo
                    })
                    self.logger.info(f"Edital salvo como: {caminho_baixado}")
        else:
            self.logger.info("Nenhum link de edital encontrado nesta página")

        yield item


if __name__ == '__main__':
    # Configurar argumentos de linha de comando
    parser = argparse.ArgumentParser(description='Scrapy para imóveis da Caixa Econômica Federal')
    parser.add_argument('--cidade', '-c', 
                       default='COTIA',
                       help='Nome da cidade para buscar imóveis (default: COTIA)')
    parser.add_argument('--listar-cidades', '-l',
                       action='store_true',
                       help='Lista todas as cidades disponíveis')
    
    args = parser.parse_args()
    
    # Se solicitado, apenas listar cidades
    if args.listar_cidades:
        print("Buscando lista de cidades disponíveis...")
        import requests
        
        response = requests.post(
            'https://venda-imoveis.caixa.gov.br/sistema/carregaListaCidades.asp',
            headers={
                'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            },
            data={
                'cmb_estado': 'SP',
                'cmb_cidade': '9859',
                'cmb_tp_venda': '',
                'cmb_tp_imovel': 'Selecione',
                'cmb_area_util': 'Selecione',
                'cmb_faixa_vlr': 'Selecione',
                'cmb_quartos': 'Selecione',
                'cmb_vg_garagem': 'Selecione',
                'strValorSimulador': '',
                'strAceitaFGTS': '',
                'strAceitaFinanciamento': ''
            }
        )
        
        response.encoding = 'utf-8'
        print("\nCidades disponíveis em São Paulo:")
        print("=" * 50)
        
        # Usar regex para encontrar todas as cidades
        todas_cidades = re.findall(r"<option value='(\d+)'>([^<]+)<br>", response.text)
        
        # Ordenar por nome da cidade
        todas_cidades.sort(key=lambda x: x[1])
        
        for codigo, nome_cidade in todas_cidades:
            if codigo != '':  # Pular o "Selecione"
                print(f"{nome_cidade.strip()} (Código: {codigo})")
        sys.exit(0)
    
    # Configurar nome do arquivo de saída baseado na cidade e data
    cidade_arquivo = args.cidade.lower().replace(' ', '_')
    data_hoje = datetime.now().strftime('%d-%m-%Y')
    arquivo_saida = f'imoveis_{cidade_arquivo}_{data_hoje}.json'
    
    settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'ROBOTSTXT_OBEY': False,
        'FEEDS': {
            arquivo_saida: {
                'format': 'json',
                'overwrite': True,
                'item_export_kwargs': {
                    'ensure_ascii': False  # Permitir caracteres não-ASCII (acentos)
                }
            }
        },
        'LOG_LEVEL': 'INFO',
        'RETRY_TIMES': 3,
        'RETRY_HTTP_CODES': [500, 502, 503, 504, 408, 429],
        'DOWNLOAD_DELAY': 2,  # Delay entre requisições para evitar sobrecarga
        'RANDOMIZE_DOWNLOAD_DELAY': 0.5,  # Randomiza o delay
        'CONCURRENT_REQUESTS': 1,  # Reduz para 1 para evitar sobrecarga do servidor
        'COOKIES_ENABLED': True,
        'DOWNLOAD_TIMEOUT': 30,
        'HTTPERROR_ALLOWED_CODES': [500],  # Permite capturar erro 500 para debug
    }

    print(f"Iniciando busca de imóveis para: {args.cidade.upper()}")
    print(f"Arquivo de saída: {arquivo_saida}")
    
    process = CrawlerProcess(settings)
    process.crawl(ImoveisCaixaSpider, cidade_nome=args.cidade.upper())
    process.start()