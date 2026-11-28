# doxoade\docs\Protocols\ProDeNov.md
# PROTOCOLO DE DESENVOLVIMENTO NOVISSIMO / ProDeNov
## Glossario:
singular; plural com repetição ex: S. Ss.
Sistema - S./Ss.
Ecosistema - eco/ecos

## Desenvolvimento:
este é o novo protocolo simplificado e sucinto de desenvolveimento do doxoade. basicamente outros protocolos são muito estenço e detalhados desnecessariamente, então protocolo Novissimo vai lidar com esta direção.
0. Complexidade: a complexidade é determinada da seguinte forma:
  0.0. Thirdpaty: se o sistema é desenvolvido por terceiros. ouseja, existe grau de adaptação com todo aparato do software.
  0.1. Devflow: se a complexidade interfere no worflow de desenvolvimento, ouseja, conceber, placeholder, implementação, diagnostico, atualização.
  0.2. Rabbit Hole: se a complexidade da API, versão e dependencia acaba trazendo um desenvolvimento demorado de features.
  0.3. Sensibilidade: Sistemas de performace podem pesar conforme as features implementadas, geralmente prog. orientada a eventos tem essa caracteristica.
  0.4. Revisitar: revisitar features para atualiza-las todo tempo por causar de outro contra tempo.
  0.5. particularidade: sistemas podem ser solicitações naqual não podem ser identificadas facilmente, derrepende um sistema que precisa de admin e falha dando timedout é um exemplo classico no eco. windowns. ou o silencio do pty que indica flag 1 ouseja tudo funcioando(veja 3.1.6.)
1. planejamento: o planejarmento deve se basear no contexto da implementação, ouseja Sistema operacional, ferramentas usadas no contexto, como python 3.12, e objetivo e compatibilidade.
  1.0. seguir o protocolo ProDeNov obrigatoriamente. a interpretação caso não implicita deve ser feita a decisão por parte do leitor, e a viabilidade da aplicação do protocolo pode ser questionado para critica construtiva e evoulução continua.
  1.1. faça brainstoming do que é desejado e depois analise de viabilidade, manutenção e escalabilidade posteriormente
  1.2. tasklist de features e checklist de implementação, revisão, plano A á C e implementação. 
   1.2.1. os sistemas devem ter na sua implementação, dito capitulo, deve ter na parte do capitulo um pano A e B no minimo, pois caso haja falha, tera um plano B, isso aumenta a segurança da implementação.
  1.3. revisão de regressão deve ser colocada na tasklist e checklist.
  1.4. prazo e prioridade do sistema(automatico ou manual).
  1.5. estruturar um rascunho geral do sistema pode garantir uma maior qualidade ao desenvolvimento incremental dos sistemas. talqual como uma pintura, um rascunho ajuda muito como referencia.
2. placeholders: deve se estabelecer o que sera usado e preparar os placeholder naqual é o esboço do sistema, neste sera estabilicido os seguintes elementos:
  2.1. os arquivos com seus objetivos, obs: limite de 50kb. os arquivos devem ter o seguinte modelo:
    2.1.1. o comentario com o local relativo ao projeto, exemplo pratico # RAIZ/DIRETORIO/ARQUIVO.xyz . outro exemplo real: "# doxoade/commands/lite_xl_systems/template/03_tab_colors.lua"
    2.1.2. depois do anterior deve colocar o docstrings com o objetivo arquivo e especificações exemplo: """ Interface CLI para Orquestração, Diag. Forense, Verificação de Templates e Reinício. """
    2.1.3.  imports, neste sera colocado os imports que seram usados naquele arquivo.
      2.1.3.1. obs: em database não se usa o sqlite, se delega a um arquivo para este fim por razões de segurança.
    2.1.4. esboço de funções. neste sera esboçado funções, nestas sera explicado sua atividade no docstring e sera desenhado um fluxo
    2.1.5. Integração, dependendo se já existir delegações na arquitetura existente, vai ser necessario adaptar ou adequar.
    2.1.6. boundaries e Concerns: os sistemas devem ter suas responsabilidade no seus devido objetivo, e devem ser seperados, o contrario só se aplica dentro do contexo. mas é interresante que a orquestraçao faça a normalizaçao ou a priorizaçao adequada das operações que seram feitas.
      2.1.6.1. Source Level - Componenetes internos separados; ex. classes, interfaces, e modulos.
      2.1.6.2. Domain-Driven Design - Separação por dominio, ex. linguagem, dados, ou contexto.
      2.1.6.3. Deploy & Runner - separações de rede por conteiners, serviços, database ou API.
      2.1.6.4. Separation of Concerns - Modularizar partes internas de um sistema em seu campo, separar UI, Logicas e APIs.
      2.1.6.5. Contexto, sistemas podem ter enfocos diferentes como aspecto ou concepts oriented, então o sistema deve ser analisado antes de trabalhos.
      2.1.6.5. Outlines:
        Matematica/calculo,
        Algoritmos,
        Estrutura de dados,
        Inteligencia Artifial/Tomada de decisão automatica,
        Network/Rede,
        Cibersegurança,
        Graficos,
        Processamento,
        Database/Preservação,
        Linguagem/Compilação,
        Arquiteturas,
        Computação Cientifica/Teorica,
        Engenharia,
        Programação,
        Profissão/Etica,
        Historia/Filosofia.
3. questões tecnicas: elaborarei sobre tecnicidades chatas aqui
  3.1. recomenda-se usar o que esta estabilicido com mais prioridade, se possivel delegue funções ao o que já existe e tem aquele fim.
    3.1.1. se existe uma lib padrão que já cumpri aquela tarefa, use-a. só não use se o escopo ou regras não permir.
    3.1.2. dependendo do objetivo vai ser preciso criar camadas de orquestão para inter-operabilidade.
    3.1.3. num onjetivo complexo, vai ser preciso desenvolver sistemas complexos ou delegar sistemas complexos
    3.1.4. sistema de diagnostico é fundamental em qualquer sistema, ele deve responder sobre: onde?, o que?, quem?, quando?, quanto? porque? origem? e consequencias estas perguntas são essencias em diagnostico.
    3.1.5. tomar decisões baseada em evidencias tecnicas, dados reais e comprovação de teorias.
    3.1.6. Anti Long Shot policy - nao deve-se dar tiro no escuro, deve-se ter sistemas de diagnostico para problemsa complexos, deve-se obter dados por meio de sistemas, ou sondas.
    3.1.7. tabelamento e ratreio de problemas? listar sistemas e seus componentes, e dependencias pode ser util para tabelar rastreio de problemas, um sistema que depende de B e internet pode ter mecanismos para verificar falta de B ou internet. typhon serve para este tipo de tecnica.
    3.1.8. numa aplicação complexa, recomenda-se fazer funções de diagnostico para identificar problemas nas operações,
    3.1.9. testes em arquivos python ficam nos arquivos por razoes de dinamca, pelo if __name__ == "__main__": isso porque basta acionar oa rquivo que roda o teste, assim nao necessitando arquivos aparte.
      3.1.9.1. exemplo:```
if __name__ == "__main__":
    # ==========================================
    # AUTO-TESTE / VERIFICAÇÃO DIRETA
    # ==========================================
    print("[TESTE] Iniciando verificação do comando...")
    
    # 1. Teste sem argumentos
    print("\n[TESTE 1] Sem argumentos (espera [ER])")
    ret = comando([])
    assert ret == 1, "[ER] Deveria falhar sem argumentos"
    print("[OK] Teste 1 passou")
    ```
      3.1.9.2. Claro que usar pytest ou unitests e bem vindo.
4. Situações reais
  4.1. Caso o prazo não permitir o sistema estiver estavel o suficiente, pode-se não seguir o protocolo
    4.1.1. se o sistema funciona naquele contexto limitado, pode-se cosidera-lo pronto temporariamente até a proxima revisão.
  4.2. Caso o dev não estejá com a capacidade de desenvolveimento com segurança no momento, não desenvolva no periodo, ou só planeje.
    4.2.1. Esta regra é por questões de segurança contra regressões.
  4.3. na demora da resolução de um problema, deve-se focar no diagnostico e na reunião de evidencias para que o plano seja feito baseado naquele esxopo, contexto, e limitações daquele sistena. o pragmatismo é em vindo nestes momentos.
    4.3.1. investigue o obvio, sempre comece com o que você tem, caso não tenha nada, não ande no escuro, faça com que você obternha dados do sistema de forma automatica ou manual, um problema complexo deve sser resolvido baseado em contexto, se um sistema tem componente e deu problema nesles, você deve investigar os componentes e a interação deles seja ela ativa ou não. com isso pode-se descobrir divergencias com informações instruções, conflitos, versões diferentes, e até modficações necessarias e patchs.
    4.3.2. a longo prazo não hesite em fazer facilitudes para lidar com problemas ou uso dinamico das suas ferramentas, pense na economia que isso gera a longo prazo.
    4.3.3. sempre anote possibilidade de melhoria ou problemas seja num local obvio ou pratico.
5. Recomendações:
  5.1. É recomendado colocar notas tecnicas sobre problemas, é importante, é necessario colocar informações sobre o problema. pode-se colocar no codigo em docstring o erro se necessario.
  5.2. Recomenda-se fortemente que lide com o tratamento de exceptions para que falhas sejam bem informadas e previstas para que o deve não fique a ver navios com relação a erros.
  5.3. recomenda-se salvaguardas --dry-run por padrão caso o comando ou sistema manipule questões excepcionais para o workflow, features essencial e UX.
  5.4. mecanismos para verificar a integridade dos dados é essencial. recomendase um err table para fazer previsão de problemas e já ter uma solução em mente; maior exemplo desta tecnica é o doxoade typhon
  5.5. antes de comitar faça revisão vendo o diff para lidar com regressões da melhor forma.
  5.6. para não ficar preso num development hell, deve testar cada implementação adequadamente, com calma, um passo de cada vez. fazer um blitzplan é bastante recomendado, e fazer roteiro para teste e implementação é adequado.
   5.6.1. roteiro deve ter a tasklist do que vai ser feito em sequencia, com isso na ordem de capito e parte para desenvolviemnto estavel.
   5.6.2. discussão -> implementação -> teste -> discussão ou fix. este loop é o principal motor de desenvolviemnto ao executar o plano em partes.
   5.6.3. problemas arquiteturas precisa de replanejamento do plano, caso um sistema não funcione adequadamente deve ser discutirdo refazer de forma diferete, troca de versão, ou mudar para outro sistema.
   5.6.4. revisão é uma das partes mai fundamentais, ao final da implementação, deve ser discutido, como estava antes, o que mudou, o que ficou, e o que pode mudar, assim deve se discutido a manutentabilidade do sisitema e escalabilidade.
   5.6.5. glossario interno para não sobrar duvidas sobre o que são os elementos, features e afins num sistema complexo.
6. Comunicação:
 6.1. Atualiação de codigo deve seguir serto protocolo:
  6.1.1. Contexto, é preciso contextualizar o problema
  6.1.2. problema, qual o problema, o que?, onde?, quando?, porque?, quem? origem? e consequencias
  6.1.3. solução, a resposta deve ser breve, o snipped de modificação com referencia do final e começo dos codigos anteriores.
  6.1.4. previsão do resultado.
  6.1.5. citações devem ser mencionadas no codigo por razões eticas e de responsabilidade com a comunidade dev. então um comentario como: # solução de github.com/fulano/projeto ou """ fix https://site.com/exemplo/123 """
  6.1.6. Dirty - arquivo para colocar comandos para facilitar para outros devs e colaboradores.
7. Preservação e ciencia:
  7.1. Pesquisa em produção deve ser registrada, onde, quando, e o que no minimo para preservar experiencias.
  7.2. Registrar problemas é adequando e desejado.
  7.3. documentar no Docs/Research é o diretorio padrão doxoade.
  7.4. por questão de dinamismo é permitido registrar pesquisa no blitzplan.


## conceitos

Blitz Devlopmente: Desenvolvimento baseado em preparo e construção rapida de prototipos, seguindo regras simples de planejamento, planos caso ocorra problemas em cada parte do desenvolvimento. assim uma documentação dita Blitzplan ou Blueprint é feita para auxilio em projetos que exigem mais de um dia de desenvolvimento. Assim é exigido sistemas de diagnsotico para auxiliar em teste em produção. não é tolerado erros ocultos ou falta de dados de erro.
* *Plano*:       Blitzplan para preparar o que vai ser feito, é a arquitetura, a documentação que vai fazer as coisas estaveis a longo prazo, ela pode estar no local do sistema mesmo e não necessariamente no docs/ caso o dev ache mais dinamico assim.
* *Requisição*:  contexto, O que, onde, quem, quando, quanto, porque, origem e consequencias. delegações e resposabilidade das partes. com isso o que vai ser usado, aonde, por quem, quanto vai ser usado, e porque daquele sistema. respostas simples já é bom começo; exemplo simplorio: python 3.12, projeto_x/, uso para devs, pequeno porte, projeto de exemplo.
* *Segurança*:   a garantia de que um problema ocorra e tenha reversibilidade, quanto um sistema traz segurança, isso é pefeito e o objetivo da segurança. com isso, um sistema complexo que manipula sistemas sensiveis tem que ser seguro, precisa de segurança. deve ser avaliado riscos de curto, medio e longo prazo. reversibilidade da implementação é importante para estabilidade do sistema, senão possivel voltar atraz, então o sistema tem uma falha. considere seriamente ter feito backup persistente, e sistemas de reversabilidade para que acidentes de comrrompimento, acidentes, substituição acidentais ocorram.
* *Devflow*:     é quando o dev pode fazer suas atividade com tranquilidade e segurança mesmo com imprevistos, e com garantias que o trabalho não sera perdido e permanecera escalavel. assim a manutenção tem sua importancia, um codigo que segue os protocolos teram sua criação, desenvolvimento e manutenção adequada.
* *os porques*:  qual o problema, o que?, onde?, quando?, porque?, quem? origem? e consequencias
* *Preservação*: é importante dados de registro e historico por preservação e investigações com segurança.
* *roteiro*:     roteiro de implementação e testagem(RIT/Ritual) -> avaliação -> sistema de diagnostico/testagem -> implementação.
* *portabulidade*: portabilidade de sistemas complexos, é quado é possivelportar para 32bits, ou outras arquiteturas como o RISC, portabilidade de funcionamento o python faz bem, e lua tambem. mas portar sistemas em C ou outros mecanismos é mais complexo e exige sagacidade tecnica nas escolhas de sistemas que seram usados em produção.
* *Revisitação*: Voltar a desenvolver um sistema considerado velho, e continuar a voltar da onde parou ou a realizar manutenção e atualização trnaquilamente é algo bastante desejado, mesmo um terceiro consultando o sistema deve ter a experiencia tranquila

## Sistemas

NEOVULCAN:
 * *Build*: Sistema de build C multi-sistema, faz orquestração para build em diferentes sistema. o principal é 64-86x. principal tridparty usado é o gcc/w64devkit para windows 10 e 11. RISC é usado o clang

TYPHON: Sistema de diagnostico e triangulação de dados. doxoade typhon apresentou o conteito de rastreamento de problemas, posteriorment no doxly foi aprofundado o sistema para um sistema de testagem, diagnostico com profundidade para sistemas complexos. resumo: o typhon é basicmaente o traceback de sistemas complexos, table de erros, triangulação, logging e cadastro automatico de erros
 * *Rastreabilidade*: este é extremamente importante para ter um horizonte da profundidade de um problema.
 * *Caos*: Sistema de testagem para avaliar o diagnostico de problemas, para que respondam: onde? quando? o que? quem? porque? origem? e consequencia com isso é possivel triangular o problema para facilitar o resolução deste
 * *Diagnostico*: o diagnostico de problemas deve fornecer os dados do problema, o alastro, W5, e afins.
 
DOXLY: IDE naqual o doxoade adotou para usar em produção do doxoade e de outros projetos. dotada de integrações e sistemas de apoio para desenvolvimento rapido de prototipos, reparação rapida, flexibilidade e outras atividades.
 * *Automação*:
 * *Workflow*:

## Arquiteturas Especiais
 * *STRAP/Correia*: SAP/Strap processing (Streaming, Assyncronous and Pitstop), nome remete a correia de bicicleta naqual consegue se alterar em modos. é uma arquitetura que se baseia em procesamento streaming de forma assincrona que não para, fazendo pitstop naqual é acionada sem atrapalhar o work via sinal 'ready'. cada parte do processo seja indempendente e assincrona, e que já esteja preparado a atuação dos sistemas. ouseja, por exemplo no contexto do thotharchive, tera o worker para extração, sincronização e contrução de indice. a questão do pitstop é basicamente ter um sistema preparado para substituir o worker caso tenha ocorrido algum problema ou parada por alguma razão. os sistemas teria freio(backpressure) ou diminuição do processamento caso alguma parte esteja sobrecarregada. o manusei deve ter delimite para não sobrecarregar a memoria. detalhes de IO de banco de dados devem ter sua ateção ao desenvolver seu sistema, cuidado.

## Exemplos reais:

´´´python
# -*- coding: utf-8 -*-
# doxoade/commands/lite_xl_systems/cmd_typhon_deploy.py
"""
Comandos CLI para o Typhon Deploy Engine v2.0.
Separação clara entre PRODUCTION, SANDBOX e TEST modes com Launch Automático.
"""
import click
from pathlib import Path
from doxoade.tools.doxcolors import Fore, Style
from .typhon_deploy import TyphonDeployEngine

@click.group("deploy", help="🐉 Pipeline de deploy com separação produção/testes.")
def deploy_group():
    """Grupo de comandos de deploy Typhon."""
    pass

@deploy_group.command("status", help="Mostra status de todos os modos de deploy.")
@click.option("--mode", "-m", type=click.Choice(["production", "sandbox", "test"]), help="Modo específico.")
def cmd_status(mode):
    """Exibe status completo dos modos de deploy."""
    TyphonDeployEngine.print_status(mode)

@deploy_group.command("production", help="Deploy em PRODUÇÃO (com backup e launch automático).")
@click.option("--force", "-f", is_flag=True, help="Força deploy mesmo com warnings.")
@click.option("--launch/--no-launch", "-l/-nl", default=True, help="Lança o Lite XL após deploy (Padrão: True).")
def cmd_deploy_production(force, launch):
    """Deploy seguro em produção com backup e lançamento automático."""
    print(f"\n{Fore.GREEN}{Style.BRIGHT}🟢 DEPLOY PRODUCTION{Style.RESET_ALL}\n")
    result = TyphonDeployEngine.deploy("production", force=force)
    if result["success"]:
        print(f"\n{Fore.GREEN}✔ Deploy de produção concluído com sucesso!{Fore.RESET}")
        if result["backup"]:
            print(f"{Fore.CYAN}💾 Backup de segurança: {result['backup'].name}{Fore.RESET}")
        if launch:
            print()
            TyphonDeployEngine.launch("production", exorcise=False)
    else:
        print(f"\n{Fore.RED}✖ Deploy falhou: {result['error']}{Fore.RESET}")
        if result["backup"]:
            print(f"{Fore.YELLOW}🔄 Rollback automático executado.{Fore.RESET}")

@deploy_group.command("sandbox", help="Deploy em SANDBOX (isolamento total + launch automático).")
@click.option("--launch/--no-launch", "-l/-nl", default=True, help="Lança o Lite XL após deploy (Padrão: True).")
@click.option("--exorcise", is_flag=True, default=False, help="Mata instâncias antigas de sandbox.")
def cmd_deploy_sandbox(launch, exorcise):
    """Deploy isolado no sandbox sem interferir na produção."""
    print(f"\n{Fore.BLUE}{Style.BRIGHT}🔵 DEPLOY SANDBOX{Style.RESET_ALL}\n")
    result = TyphonDeployEngine.deploy("sandbox")
    if result["success"]:
        print(f"\n{Fore.GREEN}✔ Deploy de sandbox concluído!{Fore.RESET}")
        print(f"{Fore.LIGHTBLACK_EX}   Diretório isolado: {result['init'].parent}{Fore.RESET}")
        if launch:
            print()
            TyphonDeployEngine.launch("sandbox", exorcise=exorcise)
    else:
        print(f"\n{Fore.RED}✖ Deploy falhou: {result['error']}{Fore.RESET}")

´´´

exemplo de arquitetura simples de python
projeto/
  commands/
    exemplo_sys/
      cmd_exemplo.py
  tools/
    err_info.py
    elevation.py
    login.py
  tests/
    test_exemplo.py
  docs/
    history/
      vol1_exemplo.md
  setup_install.py
  README
  UPDATES ou CHAGELOG.md

isso é um exemplo bem basico, e variavel, porque num projeto C ou lua a coisa muda e pode ter bin e outros sitemas complementares importantes.
