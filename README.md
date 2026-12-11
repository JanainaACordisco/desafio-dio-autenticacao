# Autenticação defensiva — DIO

**Autora: Janaina Alvarenga Cordisco**

Neste projeto, estudo como identificar falhas de autenticação concentradas em uma conta e falhas distribuídas entre várias contas. Minha prática usa eventos fictícios de FTP, Web e SMB, sem enviar tentativas de senha a serviços reais.

## Laboratório real

Usei o Windows 11 Pro, com AMD Ryzen 5 5600X e 32 GB de RAM. O VirtualBox 7.2.22 foi instalado pela interface do Windows e abri duas máquinas virtuais:

| Máquina | Recursos | Rede configurada |
| --- | --- | --- |
| Kali Linux 2026.3 AMD64 | 4 GB de RAM, 2 CPUs | Host-only |
| Metasploitable 2, Ubuntu 32 bits | 2 GB de RAM, 1 CPU | Host-only; adaptadores 2–4 desabilitados |

Baixei o VirtualBox no [site oficial](https://www.virtualbox.org/wiki/Downloads) e o Kali na [página oficial de VMs](https://www.kali.org/get-kali/#kali-virtual-machines). Extraí `kali-linux-2026.3-virtualbox-amd64.7z` e registrei a configuração `.vbox` com seu disco `.vdi`.

O arquivo `metasploitable-linux-2.0.0.zip` veio do [SourceForge](https://sourceforge.net/projects/metasploitable/), indicado pela [Rapid7](https://docs.rapid7.com/metasploit/metasploitable-2/). Extraí o arquivo e associei `Metasploitable.vmdk` à segunda VM. A comparação independente dos hashes ainda não foi realizada.

### Kali iniciado

![Desktop real do Kali no VirtualBox](images/01-kali-desktop.png)

*Sessão gráfica do Kali iniciada, com o gerenciador de arquivos aberto. Esta captura não comprova execução do simulador.*

### Metasploitable iniciado

![Metasploitable 2 após concluir a inicialização](images/02-metasploitable-inicializado.png)

*Inicialização concluída até o prompt de login. Ocultei somente a linha de credenciais padrão impressa pelo sistema; o restante é a captura real. Não executei ataques ou testes de autenticação nos serviços da VM.*

Configurei host-only nas duas VMs, sem bridge ou redirecionamento de portas. No Metasploitable, conferi também pela configuração do VirtualBox que apenas o adaptador 1 estava habilitado: `nic1="hostonly"`, com `nic2` até `nic8` definidos como `none`. Esse modo permite comunicação com o hospedeiro. Não desativei recursos de segurança do Windows nem alterei o WSL.

O Metasploitable exibiu um aviso de `soft lockup` durante o boot, mas depois iniciou. O VirtualBox registrou uso do mecanismo NEM com o hipervisor do Windows ativo.

## Simulador defensivo

O [simular.py](simular.py) recebe eventos com segundo, serviço, conta, origem fictícia e resultado. Não recebe senhas e não abre conexões de rede. Uso uma janela móvel de 60 segundos:

1. Três falhas anteriores na mesma conta e serviço restringem o evento seguinte enquanto as falhas estiverem na janela.
2. Falhas em três contas distintas da mesma origem e serviço geram um alerta.

| Cenário | Resultado esperado pelo código |
| --- | --- |
| FTP | O sucesso fictício aos 15 s fica restrito; aos 75 s é aceito após a expiração das falhas. |
| Web | A quarta tentativa da mesma conta fica restrita. |
| SMB | A terceira conta distinta da mesma origem gera alerta. |

Os eventos devem estar em ordem cronológica. Falhas de origens diferentes somam para a mesma conta e serviço. Eventos restritos não acrescentam falhas nem prolongam a janela.

### Reprodução e testes

Com Python 3, na pasta do projeto:

```bash
python3 simular.py
python3 -m unittest -v
```

Executei esses comandos no Kali, na pasta compartilhada `/media/sf_projeto-dio`. A pasta do projeto no Windows foi disponibilizada somente para leitura na VM. Como a digitação automatizada de texto não funcionou na janela da VM, usei a integração `VBoxManage guestcontrol` para abrir o QTerminal com os comandos e seus resultados visíveis.

![Três testes concluídos no Kali](images/03-testes-kali.png)

*Execução real de `python3 -m unittest -v`: três testes, todos aprovados, com resultado `OK`.*

![Execução real do simulador Python no Kali](images/04-simulador-kali.png)

*Os três cenários foram verificados. FTP mostra restrição aos 15 s e sucesso aos 75 s; Web mostra a quarta tentativa restrita; SMB mostra o alerta entre contas.*

![Código aberto no Mousepad dentro do Kali](images/05-editor-codigo.png)

*Abri o código existente no editor gráfico Mousepad para acompanhar as regras. Não instalei dependências Python adicionais.*

Mantive os três testes de [test_simular.py](test_simular.py): soma de falhas entre origens, expiração exata aos 60 segundos e alerta dependente de contas distintas da mesma origem e serviço. O [workflow](.github/workflows/verificar.yml) executa o simulador e os testes a cada publicação. Os resultados ficam no [GitHub Actions](https://github.com/JanainaACordisco/desafio-dio-autenticacao/actions).

## Demonstração visual

A [demonstração HTML](simulacao.html) permite escolher FTP, Web ou SMB e usar **Próxima tentativa**, **Reproduzir** e **Reiniciar**. Para abrir, baixe o HTML pelo GitHub e abra-o no navegador. O GitHub exibe o código do arquivo; não há uma publicação no GitHub Pages confirmada aqui.

Abri o HTML local no Firefox do Kali e usei os controles da página nos três cenários. As decisões do HTML são previamente definidas para fins didáticos. A página não chama o Python nem valida servidores reais.

![FTP com restrição temporária e liberação](images/06-demo-ftp.png)

*Reproduzi cinco eventos de FTP. A restrição aparece em vermelho e o sucesso após a janela aparece em verde.*

![Web com quarta tentativa restrita](images/07-demo-web.png)

*Reproduzi os quatro eventos Web e conferi a restrição no último.*

![SMB com alerta de múltiplas contas](images/08-demo-alerta-smb.png)

*Reproduzi os eventos de SMB e conferi o alerta em amarelo na terceira conta distinta.*

### Conferência de rede no Kali

Executei os comandos abaixo; a consulta de rota não envia tráfego ao endereço informado:

```bash
ip -brief address
ip route
ip route get 1.1.1.1
```

![Endereço host-only e ausência de rota externa no Kali](images/09-rede-kali.png)

*O Kali recebeu `192.168.56.101/24`, tinha somente a rota local `192.168.56.0/24` e respondeu `Network is unreachable` à consulta de rota externa. Não havia rota padrão.*

Essa conferência é do Kali. Não executei a consulta de rotas dentro do Metasploitable, nem verifiquei o encaminhamento de pacotes do Windows. Portanto, a configuração host-only está comprovada no virtualizador, mas a verificação completa de isolamento da máquina vulnerável permanece uma limitação. Não utilizei seus serviços para a demonstração.

## Mitigações

Eu aplicaria limites de tentativas no servidor, MFA quando disponível, mensagens uniformes para erros de login e monitoramento por conta, origem e serviço. Para SMB, também restringiria a exposição de rede e revisaria permissões e acesso anônimo.

Um alerta entre várias contas orienta a investigação, mas não confirma password spraying sozinho: os eventos não registram senhas. Uma restrição por conta também pode afetar acessos legítimos; os limites precisam ser avaliados antes do uso em produção.

## Limitações e etapas pendentes

Concluí a montagem e a inicialização das VMs, a abertura do código no editor, a execução do Python e dos três testes e a demonstração interativa dos três cenários no Kali. Produzi nove capturas reais. O workflow da primeira publicação com as imagens também passou no GitHub Actions: [execução 48683965346](https://github.com/JanainaACordisco/desafio-dio-autenticacao/actions/runs/48683965346). Permanecem pendentes a comparação independente dos hashes dos downloads e a verificação completa do isolamento do Metasploitable. Não apresento essas verificações como concluídas.

Medusa e DVWA permanecem apenas como referências conceituais. Não foram instalados ou executados nesta prática. Este projeto não demonstra proteção efetiva de FTP, aplicações Web ou SMB reais.

## Organização e aprendizados

Mantive código, testes, HTML e workflow na estrutura simples existente. Retirei os dois arquivos de saídas antigas em texto e a ilustração SVG para evitar confundi-los com evidências atuais. As imagens em `images/` são capturas reais das VMs.

Aprendi a distinguir a configuração do laboratório da validação de controles. Iniciar uma VM não comprova isolamento de rede, e reproduzir eventos fictícios não comprova a segurança de um serviço. Correlacionar falhas entre contas permite perceber comportamentos que uma análise isolada por usuário pode deixar passar.

## Referências

- [Material do desafio DIO](https://hermes.dio.me/files/assets/2dd3d3ad-b7e5-4325-8d1d-ddd8e7205fea.pdf)
- [VirtualBox](https://www.virtualbox.org/)
- [Kali Linux](https://www.kali.org/)
- [Metasploitable 2 — Rapid7](https://docs.rapid7.com/metasploit/metasploitable-2/)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
