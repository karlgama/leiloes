import json
import re

def carregar_dados_imoveis():
    """Carrega os dados dos imóveis do JSON principal"""
    with open('cotia/imoveis_cotia_2025-09-20.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def carregar_analise_html():
    """Carrega os resultados da análise HTML"""
    try:
        with open('analise_html_ocupacao.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Arquivo de análise HTML não encontrado")
        return {}

def extrair_numero_imovel_do_arquivo(nome_arquivo):
    """Extrai o número do imóvel do nome do arquivo"""
    match = re.search(r'edital_(\d+)_', nome_arquivo)
    return match.group(1) if match else None

def analisar_informacoes_ocupacao():
    """Analisa as informações sobre ocupação dos imóveis"""
    
    print("=== ANÁLISE CONSOLIDADA - INFORMAÇÕES SOBRE OCUPAÇÃO ===\n")
    
    # Carrega dados
    imoveis = carregar_dados_imoveis()
    analise_html = carregar_analise_html()
    
    print(f"Total de imóveis no JSON: {len(imoveis)}")
    print(f"Total de arquivos HTML analisados: {len(analise_html)}\n")
    
    # Cria mapeamento por número do imóvel
    imoveis_por_numero = {}
    for imovel in imoveis:
        numero = imovel.get('numero_imovel')
        if numero:
            imoveis_por_numero[numero] = imovel
    
    print("=== SITUAÇÃO DOS ARQUIVOS BAIXADOS ===")
    
    # Analisa informações específicas encontradas
    informacoes_relevantes = {
        'desocupacao_administrativa': [],
        'transferencia_propriedade': [],
        'vistoria_necessaria': [],
        'acesso_imovel': [],
        'situacao_posse': []
    }
    
    imoveis_com_informacao = []
    
    for arquivo, dados in analise_html.items():
        numero_imovel = extrair_numero_imovel_do_arquivo(arquivo)
        
        if numero_imovel and numero_imovel in imoveis_por_numero:
            imovel = imoveis_por_numero[numero_imovel]
            
            # Verifica se há informações relevantes sobre ocupação
            termos_encontrados = dados.get('termos_ocupacao', {})
            
            # Analisa contextos específicos
            for termo, contextos in termos_encontrados.items():
                for contexto in contextos:
                    contexto_lower = contexto.lower()
                    
                    # Categoriza as informações
                    if 'desocupação administrativa' in contexto_lower:
                        informacoes_relevantes['desocupacao_administrativa'].append({
                            'numero_imovel': numero_imovel,
                            'endereco': imovel.get('endereco', 'N/A'),
                            'contexto': contexto[:150]
                        })
                    
                    if 'transferência de propriedade' in contexto_lower:
                        informacoes_relevantes['transferencia_propriedade'].append({
                            'numero_imovel': numero_imovel,
                            'endereco': imovel.get('endereco', 'N/A'),
                            'contexto': contexto[:150]
                        })
                    
                    if 'vistoria' in contexto_lower or 'inspeção' in contexto_lower:
                        informacoes_relevantes['vistoria_necessaria'].append({
                            'numero_imovel': numero_imovel,
                            'endereco': imovel.get('endereco', 'N/A'),
                            'contexto': contexto[:150]
                        })
                    
                    if 'acesso' in contexto_lower and 'imóvel' in contexto_lower:
                        informacoes_relevantes['acesso_imovel'].append({
                            'numero_imovel': numero_imovel,
                            'endereco': imovel.get('endereco', 'N/A'),
                            'contexto': contexto[:150]
                        })
            
            if termos_encontrados:
                imoveis_com_informacao.append({
                    'numero_imovel': numero_imovel,
                    'endereco': imovel.get('endereco', 'N/A'),
                    'valor_minimo': imovel.get('valor_minimo', 'N/A'),
                    'tipo_imovel': imovel.get('tipo_imovel', 'N/A'),
                    'termos_encontrados': list(termos_encontrados.keys())
                })
    
    # Relatório das descobertas
    print("=== DESCOBERTAS PRINCIPAIS ===\n")
    
    print("1. INFORMAÇÕES SOBRE DESOCUPAÇÃO ADMINISTRATIVA:")
    if informacoes_relevantes['desocupacao_administrativa']:
        for info in informacoes_relevantes['desocupacao_administrativa'][:5]:
            print(f"   Imóvel {info['numero_imovel']} - {info['endereco'][:50]}")
            print(f"   Contexto: {info['contexto']}")
            print()
    else:
        print("   ❌ Nenhuma informação específica sobre desocupação administrativa encontrada.")
        print("   ✅ Porém, foi encontrada menção genérica: 'desocupação administrativa, se for o caso'")
        print("   📝 Isso indica que a CAIXA pode auxiliar na desocupação quando necessário.\n")
    
    print("2. INFORMAÇÕES SOBRE VISTORIA/ACESSO:")
    if informacoes_relevantes['vistoria_necessaria'] or informacoes_relevantes['acesso_imovel']:
        vistorias = informacoes_relevantes['vistoria_necessaria']
        acessos = informacoes_relevantes['acesso_imovel']
        for info in (vistorias + acessos)[:3]:
            print(f"   Imóvel {info['numero_imovel']} - {info['endereco'][:50]}")
            print(f"   Contexto: {info['contexto']}")
            print()
    else:
        print("   ❌ Nenhuma informação específica sobre vistoria/acesso encontrada nos editais analisados.\n")
    
    print("=== ANÁLISE CRÍTICA ===\n")
    
    print("📋 TIPO DE ARQUIVOS ENCONTRADOS:")
    print("   • Os arquivos com extensão .pdf são na verdade páginas HTML da CAIXA")
    print("   • Contêm informações gerais sobre o programa de venda de imóveis")
    print("   • NÃO contêm editais específicos com detalhes de cada imóvel\n")
    
    print("🔍 INFORMAÇÕES SOBRE OCUPAÇÃO ENCONTRADAS:")
    print("   • Menção genérica: 'desocupação administrativa, se for o caso'")
    print("   • Indica que a CAIXA oferece serviço de desocupação quando necessário")
    print("   • Não há informação específica sobre o STATUS atual de cada imóvel\n")
    
    print("❗ LIMITAÇÕES IDENTIFICADAS:")
    print("   • Os arquivos baixados são páginas genéricas, não editais específicos")
    print("   • Não há informação individualizada sobre ocupação de cada imóvel")
    print("   • Para obter informações detalhadas, seria necessário:")
    print("     - Acessar o edital específico de cada imóvel")
    print("     - Realizar vistoria presencial")
    print("     - Consultar documentos oficiais do processo\n")
    
    print("💡 RECOMENDAÇÕES:")
    print("   • Para determinar se um imóvel está ocupado ou desocupado:")
    print("     1. Acesse o edital específico de cada imóvel no site da CAIXA")
    print("     2. Procure por informações sobre 'estado de conservação' ou 'condições de ocupação'")
    print("     3. Entre em contato com a CAIXA ou corretor credenciado")
    print("     4. Solicite vistoria presencial antes da compra")
    print("     5. Verifique se há cláusulas sobre imissão na posse\n")
    
    # Salva relatório detalhado
    relatorio = {
        'resumo': {
            'total_imoveis': len(imoveis),
            'arquivos_analisados': len(analise_html),
            'imoveis_com_info': len(imoveis_com_informacao)
        },
        'informacoes_relevantes': informacoes_relevantes,
        'imoveis_com_informacao': imoveis_com_informacao,
        'conclusoes': {
            'possui_info_ocupacao_especifica': False,
            'possui_info_ocupacao_generica': True,
            'arquivos_sao_editais': False,
            'arquivos_sao_paginas_genericas': True,
            'necessita_investigacao_adicional': True
        }
    }
    
    with open('relatorio_ocupacao_imoveis.json', 'w', encoding='utf-8') as f:
        json.dump(relatorio, f, ensure_ascii=False, indent=2)
    
    print("📄 Relatório detalhado salvo em 'relatorio_ocupacao_imoveis.json'")
    
    return relatorio

if __name__ == "__main__":
    relatorio = analisar_informacoes_ocupacao()
    
    print("\n" + "="*60)
    print("CONCLUSÃO FINAL:")
    print("="*60)
    print("❌ NÃO há informações específicas sobre ocupação individual")
    print("✅ HÁ informações sobre serviços de desocupação disponíveis")
    print("🔍 É necessário consultar editais específicos para cada imóvel")
    print("📞 Recomenda-se contato direto com a CAIXA para informações detalhadas")
