import { useState } from "react";
import axios from "axios";

export default function ChatBotPopup({ applyRecommendation, sensorData }) {
  const [messages, setMessages] = useState([
    { from: "bot", text: "Hello! I can help you with plant optimization." }
  ]);
  const [input, setInput] = useState("");
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input) return;

    const userMsg = { from: "user", text: input };
    setMessages(prev => [...prev, userMsg]);

    try {
      setLoading(true);
      const response = await axios.post(`${process.env.REACT_APP_BACKEND_URL}/chatbot`, { message: input, sensor: sensorData });

      console.log("ChatBot response:", response.data);

      // First add the reply text
      setMessages(prev => [
        ...prev,
        { from: "bot", text: response.data.reply }
      ]);

      // Then add each recommendation as its own styled card
      if (response.data.recommendations?.length > 0) {
        response.data.recommendations.forEach((rec) => {
          setMessages(prev => [
            ...prev,
            {
              from: "bot",
              text: rec.recommendation,
              priority: rec.priority,
              action: () => {
                if (rec.recommendation.toLowerCase().includes("emissions")) {
                  applyRecommendation({ emissions: -50 });
                }
                if (rec.recommendation.toLowerCase().includes("feed")) {
                  applyRecommendation({ feederRate: +20 });
                }
                if (rec.recommendation.toLowerCase().includes("grinding")) {
                  applyRecommendation({ grindingPower: +10 });
                }
              }
            }
          ]);
        });
      }
    } catch (err) {
      console.error("ChatBot API error:", err);
      setMessages(prev => [
        ...prev,
        { from: "bot", text: "Sorry, something went wrong." }
      ]);
    } finally {
      setLoading(false);
    }

    setInput("");
  };

  return (
    <>
      {/* Floating Button */}
      <button
        onClick={() => setOpen(!open)}
        className="fixed bottom-6 right-6 bg-purple-500 text-white p-4 rounded-full shadow-lg z-50"
      >
        Chat
      </button>

      {/* Chat Popup */}
      {open && (
        <div className="fixed bottom-20 right-6 w-80 bg-gray-900 border border-gray-700 rounded-lg shadow-lg z-50 flex flex-col">
          <div className="p-4 border-b border-gray-700 font-bold text-purple-400">
            Plant ChatBot {loading && "(Loading...)"}
          </div>

          <div className="flex-1 p-2 overflow-y-auto h-64">
            {messages.map((msg, i) => (
              <div key={i} className={msg.from === "user" ? "text-right mb-2" : "text-left mb-2"}>
                {msg.from === "bot" ? (
                  <div className="bg-gray-800 text-white p-2 rounded-lg shadow-md inline-block max-w-xs">
                    <div className="font-semibold text-purple-300">{msg.text}</div>
                    {msg.priority && (
                      <div className="text-xs text-yellow-400 mt-1">
                        Priority: {msg.priority}
                      </div>
                    )}
                    {msg.action && (
                      <button
                        className="mt-2 bg-green-500 text-black px-2 py-1 rounded text-sm"
                        onClick={msg.action}
                      >
                        Apply
                      </button>
                    )}
                  </div>
                ) : (
                  <span className="bg-purple-400 text-black inline-block px-2 py-1 rounded">
                    {msg.text}
                  </span>
                )}
              </div>
            ))}
          </div>

          <div className="flex p-2 border-t border-gray-700 gap-2">
            <input
              type="text"
              className="flex-1 p-2 rounded text-black"
              placeholder="Ask about CO₂, efficiency..."
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === "Enter" && sendMessage()}
            />
            <button className="bg-purple-400 p-2 rounded" onClick={sendMessage}>
              Send
            </button>
          </div>
        </div>
      )}
    </>
  );
}
