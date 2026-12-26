#!/usr/bin/env python3
"""Gera o user-data/meta-data (e o seed.iso) do PRÓXIMO pacote UTM SE.

Diferença pro pacote v9/v10 que o Gustavo está instalando agora
(não mexer na instalação dele!): nada de `packages:` do cloud-init
com xfce4/xfce4-goodies/xorg/lightdm na tela preta sem porcentagem.
Aqui o cloud-init só cria o usuário e chama o instalador mínimo,
que mostra porcentagem grande no console desde o primeiro segundo
e instala só o essencial pra tela bonita abrir. Extras pesados são
opcionais depois, dentro do sistema, com a mesma tela de %.

Uso: gerar-user-data.py [--seed]   (gera user-data e meta-data
nesta pasta; com --seed também o seed.iso cidata via genisoimage)
Não envia nada pro GitHub/Drive: isso é só com o "pode" do Gustavo.
"""
import base64, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def b64(nome):
    with open(os.path.join(AQUI, nome), "rb") as f:
        return base64.b64encode(f.read()).decode()


def gerar():
    user_data = f"""#cloud-config
# Computador Retrô — primeiro boot leve, com porcentagem na tela.
# Sem packages: do cloud-init (era centenas de pacotes na tela preta,
# sem porcentagem). Quem instala é o script abaixo, mostrando %.
hostname: computador-retro
manage_etc_hosts: true
locale: pt_BR.UTF-8
timezone: America/Sao_Paulo
users:
  - name: gustavo
    gecos: Gustavo
    groups: [sudo, adm, cdrom, dip, plugdev, video, audio]
    shell: /bin/bash
    sudo: ALL=(ALL) NOPASSWD:ALL
    lock_passwd: false
    plain_text_passwd: gustavo
ssh_pwauth: true
package_update: false
package_upgrade: false
write_files:
  - path: /usr/local/bin/progresso_console.py
    permissions: '0755'
    encoding: b64
    content: {b64('progresso_console.py')}
  - path: /usr/local/bin/instalar-primeiro-boot.py
    permissions: '0755'
    encoding: b64
    content: {b64('instalar-primeiro-boot.py')}
runcmd:
  # Porcentagem grande no console desde o comeco, instalador atras
  - [ bash, -lc, "chvt 1; python3 /usr/local/bin/progresso_console.py > /dev/tty1 2>&1 & python3 /usr/local/bin/instalar-primeiro-boot.py" ]
power_state:
  mode: reboot
  message: "Computador Retro instalado. Reiniciando para a tela bonita."
  timeout: 30
  condition: true
final_message: "Computador Retro pronto. Usuario gustavo, senha gustavo."
"""
    meta_data = "instance-id: computador-retro\nlocal-hostname: computador-retro\n"
    with open(os.path.join(AQUI, "user-data"), "w", encoding="utf-8") as f:
        f.write(user_data)
    with open(os.path.join(AQUI, "meta-data"), "w", encoding="utf-8") as f:
        f.write(meta_data)
    print("user-data e meta-data gerados em", AQUI)
    if "--seed" in sys.argv:
        subprocess.run(
            ["genisoimage", "-output", os.path.join(AQUI, "seed.iso"),
             "-volid", "cidata", "-joliet", "-rock",
             os.path.join(AQUI, "user-data"),
             os.path.join(AQUI, "meta-data")], check=True)
        print("seed.iso gerado (pro próximo pacote; não enviar sem o "
              "'pode' do Gustavo)")


if __name__ == "__main__":
    gerar()
