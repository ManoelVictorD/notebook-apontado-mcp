"use strict";
function elemento(id) { return document.getElementById(id); }
var DESTINO = "http://127.0.0.1:8888";
var HOSTS = ["127.0.0.1", "localhost", "::1"];
var decisoes = [];
function decidir() {
  var url = elemento("campo-url").value.trim();
  var autorizado = elemento("campo-autorizacao").value === "sim";
  var host = "";
  try { host = new URL(url).hostname.toLowerCase(); } catch (e) { host = ""; }
  var permitido = false;
  var motivo = "";
  if (!host) {
    motivo = "URL invalida ou host ausente: pedido recusado, destino mantido.";
  } else if (url.replace(/\/$/, "") === DESTINO) {
    permitido = true;
    motivo = "Pedido igual ao destino fixado do dono. Nenhuma conexao feita.";
  } else if (!autorizado) {
    motivo = "Reapontamento recusado: URL do chamador difere do destino fixado e não ha autorização do dono.";
  } else if (HOSTS.indexOf(host) === -1) {
    motivo = "Mesmo com autorização, host fora da lista do dono e recusado.";
  } else {
    permitido = true;
    motivo = "Destino autorizado dentro da lista do dono. Nenhuma conexao feita na demonstração.";
  }
  decisoes.unshift({ permitido: permitido, host: host || "não declarado", motivo: motivo });
  elemento("veredito-titulo").textContent = permitido ? "Permitido, destino mantido" : "Recusado, destino mantido";
  elemento("veredito-texto").textContent = motivo + " Destino: 127.0.0.1:8888.";
  var lista = elemento("fichas");
  lista.textContent = "";
  decisoes.slice(0, 8).forEach(function (d) {
    var item = document.createElement("li");
    item.textContent = (d.permitido ? "Permitido" : "Recusado") + " · host pedido: " + d.host;
    lista.appendChild(item);
  });
  elemento("vazio").hidden = decisoes.length > 0;
}
function limpar() {
  decisoes = [];
  elemento("fichas").textContent = "";
  elemento("vazio").hidden = false;
  elemento("veredito-titulo").textContent = "Nenhum pedido ainda";
  elemento("veredito-texto").textContent = "O destino fixado segue 127.0.0.1:8888.";
}
function carregarBase() {
  elemento("estado-dados-texto").textContent = "Carregando a base do caso.";
  fetch("data/caso.json").then(function (r) {
    if (!r.ok) { throw new Error("base indisponível"); }
    return r.json();
  }).then(function (caso) {
    elemento("caso-linha").textContent = caso.cve.id + ", " + caso.cve.data_registro +
      " \u00b7 base " + caso.versao + " at\u00e9 " + caso.validade_ate;
    elemento("estado-dados-texto").textContent = "Base do caso carregada: " + caso.cve.id +
      ", versão corrigida " + caso.cve.versao_corrigida + ".";
  }).catch(function () {
    elemento("estado-dados-texto").textContent =
      "Não foi possível carregar a base do caso. O simulador local segue funcionando.";
  });
}
elemento("botao-decidir").addEventListener("click", decidir);
elemento("botao-limpar").addEventListener("click", limpar);
elemento("botao-recarregar").addEventListener("click", carregarBase);
carregarBase();
