import { useState, useEffect } from "react";
import api from "./api";

function App() {
  const [stocks, setStocks] = useState(["AAPL", "GOOG", "TSLA"]);
  const [prices, setPrices] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [newSymbol, setNewSymbol] = useState("");
  const [newCompany, setNewCompany] = useState("");

  const [searchSymbol, setSearchSymbol] = useState("");
  const [searchResult, setSearchResult] = useState(null);

  const [history, setHistory] = useState({});
  const [updatePriceSymbol, setUpdatePriceSymbol] = useState("");
  const [updatePriceValue, setUpdatePriceValue] = useState("");

  // Fetch latest prices
  const fetchPrices = async () => {
    setLoading(true);
    setError(null);
    try {
      const results = await Promise.all(
        stocks.map(async (symbol) => {
          try {
            const res = await api.get(`/stocks/${symbol}/price`);
            return { symbol, price: res.data.price };
          } catch (e) {
            console.error(`Failed to fetch ${symbol}:`, e);
            return { symbol, price: "N/A" };
          }
        })
      );

      const newPrices = {};
      results.forEach((r) => (newPrices[r.symbol] = r.price));
      setPrices(newPrices);
    } catch (e) {
      console.error("Unexpected error:", e);
      setError("Something went wrong while fetching stocks.");
    } finally {
      setLoading(false);
    }
  };

  // Fetch price history for a symbol
  const fetchHistory = async (symbol) => {
    try {
      const res = await api.get(`/stocks/${symbol}/history?limit=5`);
      setHistory((prev) => ({ ...prev, [symbol]: res.data }));
    } catch (e) {
      console.error(`Failed to fetch history for ${symbol}:`, e);
      setHistory((prev) => ({ ...prev, [symbol]: [] }));
    }
  };

  useEffect(() => {
    fetchPrices();
    const interval = setInterval(fetchPrices, 10000);
    return () => clearInterval(interval);
  }, [stocks]);

  // Add new stock
  const handleAddStock = async () => {
    if (!newSymbol || !newCompany) return;
    try {
      await api.post("/stocks", { symbol: newSymbol, company_name: newCompany });
      setStocks([...stocks, newSymbol.toUpperCase()]);
      setNewSymbol("");
      setNewCompany("");
    } catch (e) {
      console.error("Failed to add stock:", e);
      alert(e.response?.data?.detail || "Failed to add stock");
    }
  };

  // Search for a stock
  const handleSearch = async () => {
    if (!searchSymbol) return;
    try {
      const res = await api.get(`/stocks/${searchSymbol}/price`);
      setSearchResult({ symbol: searchSymbol.toUpperCase(), price: res.data.price });

      if (!stocks.includes(searchSymbol.toUpperCase())) {
        setStocks([...stocks, searchSymbol.toUpperCase()]);
      }
    } catch (e) {
      console.error("Failed to fetch stock:", e);
      setSearchResult({ symbol: searchSymbol.toUpperCase(), price: "N/A" });
    }
  };

  // Update price manually
  const handleUpdatePrice = async () => {
    if (!updatePriceSymbol || !updatePriceValue) return;
    try {
      await api.post(`/stocks/${updatePriceSymbol}/update_price`, {
        price: parseFloat(updatePriceValue),
      });
      fetchPrices();
      fetchHistory(updatePriceSymbol);
      setUpdatePriceSymbol("");
      setUpdatePriceValue("");
    } catch (e) {
      console.error("Failed to update price:", e);
      alert("Failed to update price");
    }
  };

  return (
    <div style={{ padding: "20px", fontFamily: "Arial" }}>
      <h1>Real-Time Stock Tracker</h1>

      {/* Add New Stock */}
      <div style={{ marginBottom: "20px" }}>
        <h2>Add New Stock</h2>
        <input
          placeholder="Symbol"
          value={newSymbol}
          onChange={(e) => setNewSymbol(e.target.value)}
          style={{ marginRight: "5px" }}
        />
        <input
          placeholder="Company Name"
          value={newCompany}
          onChange={(e) => setNewCompany(e.target.value)}
          style={{ marginRight: "5px" }}
        />
        <button onClick={handleAddStock}>Add</button>
      </div>

      {/* Search Stock */}
      <div style={{ marginBottom: "20px" }}>
        <h2>Search Stock</h2>
        <input
          placeholder="Symbol"
          value={searchSymbol}
          onChange={(e) => setSearchSymbol(e.target.value)}
          style={{ marginRight: "5px" }}
        />
        <button onClick={handleSearch}>Search</button>
        {searchResult && (
          <p>
            {searchResult.symbol}: {searchResult.price}
          </p>
        )}
      </div>

      {/* Update Price */}
      <div style={{ marginBottom: "20px" }}>
        <h2>Update Stock Price</h2>
        <input
          placeholder="Symbol"
          value={updatePriceSymbol}
          onChange={(e) => setUpdatePriceSymbol(e.target.value.toUpperCase())}
          style={{ marginRight: "5px" }}
        />
        <input
          placeholder="New Price"
          value={updatePriceValue}
          onChange={(e) => setUpdatePriceValue(e.target.value)}
          style={{ marginRight: "5px" }}
        />
        <button onClick={handleUpdatePrice}>Update</button>
      </div>

      {/* Stock List */}
      <div>
        <h2>All Stocks</h2>
        {loading && <p>Loading...</p>}
        {error && <p style={{ color: "red" }}>{error}</p>}
        <ul>
          {stocks.map((symbol) => (
            <li key={symbol}>
              <strong>{symbol}</strong>: {prices[symbol] ?? "N/A"}
              <button
                style={{ marginLeft: "10px" }}
                onClick={() => fetchHistory(symbol)}
              >
                Show History
              </button>
              {history[symbol] && history[symbol].length > 0 && (
                <ul>
                  {history[symbol].map((h, index) => (
                    <li key={index}>
                      {h.price} at {new Date(h.timestamp).toLocaleString()}
                    </li>
                  ))}
                </ul>
              )}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default App;
