import React, { useState, useEffect } from "react";
import { STORAGE_KEY } from "@shared/constants";

interface SettingsPanelProps {
  onClose: () => void;
}

export const SettingsPanel: React.FC<SettingsPanelProps> = ({ onClose }) => {
  const [apiKey, setApiKey] = useState("");
  const [endpoint, setEndpoint] = useState("");
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    // Load existing config
    chrome.storage.local.get([STORAGE_KEY.ENCRYPTED_API_KEY, STORAGE_KEY.USER_CONFIG], (result) => {
      if (result[STORAGE_KEY.ENCRYPTED_API_KEY]) setApiKey(result[STORAGE_KEY.ENCRYPTED_API_KEY]);
      const config = result[STORAGE_KEY.USER_CONFIG];
      if (config?.mimoApiEndpoint) setEndpoint(config.mimoApiEndpoint);
    });
  }, []);

  const handleSave = () => {
    chrome.storage.local.set({
      [STORAGE_KEY.ENCRYPTED_API_KEY]: apiKey,
      [STORAGE_KEY.USER_CONFIG]: { mimoApiEndpoint: endpoint },
    });
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="px-4 py-4">
      <div className="flex justify-between items-center mb-4">
        <span className="text-sm font-bold">⚙ 设置</span>
        <button onClick={onClose} className="text-gray-500 text-xs hover:text-gray-400">✕ 关闭</button>
      </div>

      <div className="mb-4">
        <label className="text-xs text-gray-500 block mb-1">MiMo API Key</label>
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          placeholder="sk-..."
          className="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-xs text-gray-300 focus:border-blue-600 focus:outline-none"
        />
      </div>

      <div className="mb-4">
        <label className="text-xs text-gray-500 block mb-1">API 接口地址</label>
        <input
          type="text"
          value={endpoint}
          onChange={(e) => setEndpoint(e.target.value)}
          placeholder="https://api.xiaomimimo.com/v1/chat/completions"
          className="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-xs text-gray-300 focus:border-blue-600 focus:outline-none"
        />
      </div>

      <button
        onClick={handleSave}
        className="w-full bg-blue-600 text-white text-xs py-2 rounded hover:bg-blue-500"
      >
        {saved ? "✓ 已保存" : "保存配置"}
      </button>

      <div className="mt-4 text-[10px] text-gray-600 leading-relaxed">
        <p>API Key 仅存储在本地浏览器中，不会上传到任何服务器。</p>
        <p className="mt-1">默认使用 MiMo 标准端点，留空即可。如有 Token Plan 地址可自行填写。</p>
        <p className="mt-1">配置保存后，浏览 Boss 直聘岗位页面即可自动分析。</p>
      </div>
    </div>
  );
};
