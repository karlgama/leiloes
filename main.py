import scrapy
import re
from scrapy.crawler import CrawlerProcess


# Item para armazenar os dados de cada imóvel
class ImovelItem(scrapy.Item):
    tipo_de_venda = scrapy.Field()
    titulo = scrapy.Field()
    valor_minimo = scrapy.Field()
    valor_avaliacao = scrapy.Field()
    tipo_e_quartos = scrapy.Field()
    numero_imovel = scrapy.Field()
    endereco = scrapy.Field()
    link_edital = scrapy.Field()
    link_detalhes = scrapy.Field()


# O Spider principal
class ImoveisCaixaSpider(scrapy.Spider):
    name = 'imoveis_caixa'

    # URLs dos endpoints
    api_busca_url = 'https://venda-imoveis.caixa.gov.br/sistema/carregaPesquisaImoveis.asp'
    api_lista_url = 'https://venda-imoveis.caixa.gov.br/sistema/carregaListaImoveis.asp'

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

    async def start(self):
        # Primeiro vamos acessar a página inicial para estabelecer sessão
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
        
        # Agora fazemos a primeira requisição de busca
        form_data_busca = {
            'hdn_estado': 'SP',
            'hdn_cidade': '9262',  # Código de Cotia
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

            tipo_venda = imovel.css('span.control-span-12_12 span::text').get()
            if tipo_venda:
                item['tipo_de_venda'] = tipo_venda.strip()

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
            if len(infos_gerais) >= 2:
                item['tipo_e_quartos'] = infos_gerais[0].strip()
                item['numero_imovel'] = infos_gerais[1].replace('Número do imóvel:', '').strip()
                if len(infos_gerais) > 2:
                    item['endereco'] = infos_gerais[2].strip()
            else:
                # Tentar seletores alternativos
                tipo_elem = imovel.css('font::text').getall()
                for texto in tipo_elem:
                    if 'quarto' in texto.lower() or 'casa' in texto.lower() or 'apartamento' in texto.lower():
                        item['tipo_e_quartos'] = texto.strip()
                        break
                
                numero_elem = imovel.css('font:contains("Número do imóvel")::text').get()
                if numero_elem:
                    item['numero_imovel'] = numero_elem.replace('Número do imóvel:', '').strip()

            link_detalhes_onclick = imovel.css('a:contains("Detalhes do imóvel")::attr(onclick)').get()

            if link_detalhes_onclick:
                match = re.search(r'detalhe_imovel\((\d+)\)', link_detalhes_onclick)
                if match:
                    codigo = match.group(1)
                    detalhes_url = f'https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnOrigem=busca&hdnNumImovel={codigo}'
                    item['link_detalhes'] = detalhes_url

                    yield scrapy.Request(
                        url=detalhes_url,
                        headers=self.headers,
                        callback=self.parse_detalhes,
                        meta={'item': item}
                    )
            else:
                yield item

    def parse_detalhes(self, response):
        item = response.meta['item']

        edital_link_onclick = response.css('a:contains("Baixar edital e anexos")::attr(onclick)').get()

        if edital_link_onclick:
            match = re.search(r"ExibeDoc\('(.+?)'\)", edital_link_onclick)
            if match:
                caminho_pdf = match.group(1)
                item['link_edital'] = f'https://venda-imoveis.caixa.gov.br{caminho_pdf}'

        yield item


if __name__ == '__main__':
    settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
        'ROBOTSTXT_OBEY': False,
        'FEEDS': {
            'imoveis_caixa.json': {
                'format': 'json',
                'overwrite': True,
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

    process = CrawlerProcess(settings)
    process.crawl(ImoveisCaixaSpider)
    process.start()