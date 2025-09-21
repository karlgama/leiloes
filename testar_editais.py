#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TESTE DA CORREÇÃO DE EDITAIS
Testa a nova lógica para buscar editais corretos
"""

import requests
from bs4 import BeautifulSoup
import re

def testar_busca_editais():
    """Testa a busca de editais em um imóvel específico"""
    
    print("🔍 TESTE DA NOVA LÓGICA DE BUSCA DE EDITAIS")
    print("=" * 50)
    
    # URL de teste - imóvel que sabemos que tem edital
    url = 'https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnImovel=1444414705362'
    
    try:
        print(f"📡 Fazendo request para: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        print(f"✅ Response OK - Tamanho: {len(response.text)} caracteres")
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        print("\n🔍 Buscando links de edital...")
        links_encontrados = []
        
        # Buscar todos os links com onclick
        links_onclick = soup.find_all('a', onclick=True)
        print(f"📋 Total de links com onclick encontrados: {len(links_onclick)}")
        
        for i, link in enumerate(links_onclick):
            onclick = link.get('onclick', '')
            texto = link.get_text(strip=True)
            
            # Debug de TODOS os links para entender melhor
            print(f"   Link {i+1}: onclick='{onclick}' texto='{texto}'")
            
            # Verificar se é um link de edital válido
            if 'ExibeDoc' in onclick and '/editais/' in onclick:
                print(f"   🎯 Link de edital encontrado: {onclick}")
                
                # Extrair o caminho do edital
                match = re.search(r"ExibeDoc\('([^']+)'\)", onclick)
                if match:
                    caminho_edital = match.group(1)
                    print(f"   📄 Caminho extraído: {caminho_edital}")
                    
                    # Verificar se é realmente um PDF
                    if caminho_edital.upper().endswith('.PDF'):
                        links_encontrados.append(caminho_edital)
                        print(f"   ✅ Edital válido: {caminho_edital}")
                    else:
                        print(f"   ⚠️ Não é PDF: {caminho_edital}")
        
        print(f"\n📊 RESULTADO:")
        print(f"   Total de editais válidos encontrados: {len(links_encontrados)}")
        
        for i, edital in enumerate(links_encontrados):
            print(f"   {i+1}. {edital}")
            
            # Testar se o link funciona
            url_edital = 'https://venda-imoveis.caixa.gov.br' + edital
            print(f"      URL completa: {url_edital}")
            
            try:
                # Fazer HEAD request para verificar
                head_response = requests.head(url_edital, timeout=5)
                content_type = head_response.headers.get('Content-Type', 'unknown')
                print(f"      Content-Type: {content_type}")
                print(f"      Status: {head_response.status_code}")
            except Exception as e:
                print(f"      ❌ Erro ao verificar: {e}")
        
        if len(links_encontrados) == 0:
            print("\n⚠️ Nenhum edital encontrado!")
            print("Vamos verificar o HTML...")
            
            # Buscar por palavras-chave no HTML
            html_text = response.text.lower()
            
            if 'edital' in html_text:
                print("   ✅ Palavra 'edital' encontrada no HTML")
            if 'exibedoc' in html_text:
                print("   ✅ Função 'ExibeDoc' encontrada no HTML")
            if '/editais/' in html_text:
                print("   ✅ Caminho '/editais/' encontrado no HTML")
                
            # Mostrar trechos do HTML que contêm 'edital'
            lines = response.text.split('\n')
            print("\n📄 Linhas do HTML que contêm 'edital':")
            for i, line in enumerate(lines):
                if 'edital' in line.lower():
                    print(f"   Linha {i+1}: {line.strip()[:100]}...")
                    if i > 10:  # Mostrar apenas as primeiras
                        break
        
    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    testar_busca_editais()
