#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ANÁLISE DETALHADA DO HTML - BUSCA DE EDITAIS
"""

import requests
from bs4 import BeautifulSoup
import re

def analisar_html_detalhado():
    """Analisa o HTML em detalhes para entender onde estão os editais"""
    
    print("🔍 ANÁLISE DETALHADA DO HTML")
    print("=" * 50)
    
    url = 'https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnImovel=1444414705362'
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        html_text = response.text
        
        print(f"📊 Tamanho do HTML: {len(html_text)} caracteres")
        
        # 1. Buscar todas as ocorrências de 'edital'
        print("\n1️⃣ BUSCANDO PALAVRA 'EDITAL':")
        lines = html_text.split('\n')
        edital_lines = []
        for i, line in enumerate(lines):
            if 'edital' in line.lower():
                edital_lines.append((i+1, line.strip()))
        
        print(f"   Encontradas {len(edital_lines)} linhas com 'edital'")
        for linha_num, linha in edital_lines[:10]:  # Primeiras 10
            print(f"   L{linha_num}: {linha}")
        
        # 2. Buscar por ExibeDoc
        print("\n2️⃣ BUSCANDO 'EXIBEDOC':")
        exibedoc_matches = re.findall(r'ExibeDoc[^)]*\)', html_text, re.IGNORECASE)
        print(f"   Encontradas {len(exibedoc_matches)} ocorrências")
        for match in exibedoc_matches:
            print(f"   {match}")
        
        # 3. Buscar todos os links <a>
        print("\n3️⃣ ANALISANDO TODOS OS LINKS <A>:")
        links = soup.find_all('a')
        print(f"   Total de links: {len(links)}")
        
        for i, link in enumerate(links):
            href = link.get('href', '')
            onclick = link.get('onclick', '')
            texto = link.get_text(strip=True)
            
            # Mostrar apenas links relevantes
            if any(word in texto.lower() for word in ['baixar', 'edital', 'pdf', 'download']) or href or onclick:
                print(f"   Link {i+1}:")
                print(f"      Texto: '{texto}'")
                print(f"      href: '{href}'")
                print(f"      onclick: '{onclick}'")
                print()
        
        # 4. Buscar por padrões de URL de PDF
        print("\n4️⃣ BUSCANDO PADRÕES DE PDF:")
        pdf_patterns = [
            r'/editais/[^"\']*\.pdf',
            r'/editais/[^"\']*\.PDF',
            r'\.pdf["\']',
            r'\.PDF["\']'
        ]
        
        for pattern in pdf_patterns:
            matches = re.findall(pattern, html_text, re.IGNORECASE)
            if matches:
                print(f"   Padrão '{pattern}': {matches}")
        
        # 5. Buscar elementos com class ou id relacionados
        print("\n5️⃣ BUSCANDO ELEMENTOS COM CLASSES/IDS RELEVANTES:")
        elements_with_class = soup.find_all(attrs={"class": re.compile(r'.*edital.*|.*pdf.*|.*download.*', re.I)})
        elements_with_id = soup.find_all(attrs={"id": re.compile(r'.*edital.*|.*pdf.*|.*download.*', re.I)})
        
        print(f"   Elementos com class relevante: {len(elements_with_class)}")
        for elem in elements_with_class:
            print(f"      {elem.name} class='{elem.get('class')}' texto='{elem.get_text(strip=True)[:50]}...'")
        
        print(f"   Elementos com id relevante: {len(elements_with_id)}")
        for elem in elements_with_id:
            print(f"      {elem.name} id='{elem.get('id')}' texto='{elem.get_text(strip=True)[:50]}...'")
        
        # 6. Buscar scripts que possam conter lógica de download
        print("\n6️⃣ ANALISANDO SCRIPTS:")
        scripts = soup.find_all('script')
        print(f"   Total de scripts: {len(scripts)}")
        
        for i, script in enumerate(scripts):
            script_content = script.get_text() if script.get_text() else script.get('src', '')
            if script_content and ('edital' in script_content.lower() or 'ExibeDoc' in script_content):
                print(f"   Script {i+1} (com edital/ExibeDoc):")
                print(f"      {script_content[:200]}...")
        
        # 7. Salvar HTML para análise manual
        with open('debug_html_completo.html', 'w', encoding='utf-8') as f:
            f.write(html_text)
        print(f"\n💾 HTML completo salvo em: debug_html_completo.html")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analisar_html_detalhado()
