#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TESTE RÁPIDO - NOVA LÓGICA DE EDITAIS
Testa a correção do problema de PDFs vs HTMLs
"""

from main_final import ImoveisCaixaCompleto
import os

def teste_rapido():
    print('🧪 TESTE RÁPIDO - NOVA LÓGICA DE EDITAIS')
    print('='*50)

    # Criar instância e configurar Selenium
    scraper = ImoveisCaixaCompleto('COTIA')
    
    try:
        scraper.configurar_selenium()

        # Testar com apenas 3 imóveis
        codigos_teste = ['1444414705362', '8555530443115', '8555536426476']

        print(f'📍 Testando {len(codigos_teste)} imóveis...')
        scraper.processar_todos_imoveis(codigos_teste)
        
        print(f'\n📊 RESULTADOS DO TESTE:')
        for imovel in scraper.imoveis_data:
            numero = imovel.get('numero_imovel', 'N/A')
            edital_info = imovel.get('edital_info', 'sem info')
            arquivos = len(imovel.get('arquivos_baixados', []))
            endereco = imovel.get('endereco', 'sem endereço')[:40]
            
            print(f'🏠 {numero}: {edital_info} - {arquivos} arquivos')
            print(f'   📍 {endereco}')
            
            # Mostrar detalhes dos arquivos baixados
            for arquivo in imovel.get('arquivos_baixados', []):
                nome = arquivo.get('arquivo', 'N/A')
                tamanho = arquivo.get('tamanho_bytes', 0)
                content_type = arquivo.get('content_type', 'N/A')
                print(f'   📄 {nome} ({tamanho:,} bytes, {content_type})')
        
        print(f'\n✅ Total processados: {len(scraper.imoveis_data)}')
        
    except Exception as e:
        print(f'❌ Erro no teste: {e}')
        
    finally:
        scraper.fechar_selenium()
        print('🔐 Selenium fechado')

if __name__ == "__main__":
    teste_rapido()
