import { useState, useEffect } from "react"
import './App.css'

import { listarVeiculos, type Veiculo } from "./api"

function App() {
  
  const [veiculos, setVeiculos] = useState<Veiculo[]>([])
  const [erro, setErro] = useState("")

  async function carregarVeiculos() {
    try {
      setErro("");
      const dados = await listarVeiculos()
      setVeiculos(dados)
    } catch {
      setErro("Não foi possível conectar ao backend.")
      }
  }

  useEffect(() => {
    carregarVeiculos();
  }, [])

  

  return (
    <div style={{ padding: "24px", fontFamily: "sans-serif", maxWidth: "900px", margin: "0 auto" }}>
      <h1>Gestão de Frota</h1>

      {erro && <p style={{ color: "red" }}>{erro}</p>}

      <h2>Veículos Cadastrados ({veiculos.length})</h2>

      {veiculos.length === 0 ? (
        <p>Nenhum veículo cadastrado ainda.</p>
      ) : (
        <table border={1} cellPadding={8} style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th>Placa</th>
              <th>Descrição</th>
              <th>Tipo</th>
              <th>Km Atual</th>
              <th>Próx. Revisão</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {veiculos.map((v) => (
              <tr key={v.id}>
                <td><strong>{v.placa}</strong></td>
                <td>{v.descricao}</td>
                <td>{v.tipo}</td>
                <td>{v.quilometragem} km</td>
                <td>{v.km_proxima_revisao} km</td>
                <td>{v.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default App;