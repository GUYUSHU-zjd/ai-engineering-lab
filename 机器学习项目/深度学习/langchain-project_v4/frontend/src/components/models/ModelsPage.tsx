import { useState, useEffect, useRef } from 'react';
import { fetchModelInfo } from '@/lib/api';

type ModelTab = 'digit' | 'sales';

export function ModelsPage() {
  const [tab, setTab] = useState<ModelTab>('digit');

  return (
    <div className="flex gap-4 max-md:flex-col">
      <aside className="glass rounded-2xl p-3.5 w-[180px] h-fit sticky top-16 shrink-0 max-md:static max-md:w-full">
        <div className="flex flex-col gap-1.5 max-md:flex-row">
          {[
            { id: 'digit' as const, label: '手写数字识别', icon: '🔢' },
            { id: 'sales' as const, label: '电商销售预测', icon: '📈' },
          ].map(t => (
            <button key={t.id} onClick={() => setTab(t.id)}
              className={`flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200
                ${tab === t.id ? 'gradient-brand text-white shadow-md' : 'text-slate-500 dark:text-slate-400 hover:bg-white/40'}`}>
              <span>{t.icon}</span><span>{t.label}</span>
            </button>
          ))}
        </div>
      </aside>

      <div className="flex-1 glass rounded-2xl p-5 animate-fade-in">
        {tab === 'digit' && <DigitRecognitionPanel />}
        {tab === 'sales' && <SalesPredictionPanel />}
      </div>
    </div>
  );
}

function DigitRecognitionPanel() {
  const [info, setInfo] = useState<Record<string,any>>({});
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState('');
  const [loading, setLoading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchModelInfo('/digit-recognition/info').then(setInfo).catch(() => {});
  }, []);

  const recognize = async () => {
    if (!file) return;
    setLoading(true); setResult('');
    const fd = new FormData(); fd.append('image', file);
    try {
      const res = await fetch('/api/v1/digit-recognition/predict', { method: 'POST', body: fd });
      const data = await res.json();
      if (data.success) {
        const r = data.result;
        setResult(`识别结果: ${r.predicted_digit}\n置信度: ${(r.confidence * 100).toFixed(2)}%`);
      } else {
        setResult(`识别失败: ${data.detail || '未知错误'}`);
      }
    } catch (e: any) { setResult(`请求失败: ${e.message}`); }
    setLoading(false);
  };

  return (
    <div>
      <h2 className="text-lg font-bold mb-1">🔢 手写数字识别</h2>
      <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">基于 LeNet-5bt 深度学习模型</p>
      <div className="grid grid-cols-4 gap-3 mb-5 max-md:grid-cols-2">
        {[
          { label: '模型名称', value: info.model_name || 'LeNet-5bt' },
          { label: '架构', value: 'LeNet-5bt (CNN)' },
          { label: '输入', value: '28×28 灰度图' },
          { label: '输出', value: '0-9 数字分类' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-3">
            <div className="text-xs text-slate-400">{c.label}</div>
            <div className="text-sm font-semibold">{c.value}</div>
          </div>
        ))}
      </div>

      <div className="glass rounded-xl p-8 text-center cursor-pointer border-2 border-dashed border-slate-300 dark:border-slate-700
                      hover:border-primary-500/50 hover:bg-primary-500/[0.02] transition-all duration-200"
           onClick={() => fileRef.current?.click()}>
        <div className="text-3xl mb-2">📁</div>
        <p className="text-sm text-slate-500">点击选择手写数字图像（JPG/PNG）</p>
        {file && <p className="text-sm font-medium text-primary-500 mt-1">{file.name}</p>}
        <input ref={fileRef} type="file" accept="image/*" className="hidden"
          onChange={e => setFile(e.target.files?.[0] || null)} />
      </div>

      <div className="flex gap-3 mt-4">
        <button onClick={recognize} disabled={!file || loading}
          className="gradient-brand text-white px-5 py-2.5 rounded-xl text-sm font-medium disabled:opacity-40 transition-all">
          {loading ? '识别中...' : '🔍 开始识别'}
        </button>
        <button onClick={() => { setFile(null); setResult(''); if (fileRef.current) fileRef.current.value = ''; }}
          className="glass px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-white/80 transition-all">
          🗑️ 清除
        </button>
      </div>
      {result && (
        <div className="mt-4 glass rounded-xl p-4">
          <h3 className="font-bold text-sm mb-1">📊 识别结果</h3>
          <pre className="text-sm whitespace-pre-wrap">{result}</pre>
        </div>
      )}
    </div>
  );
}

function SalesPredictionPanel() {
  const [info, setInfo] = useState<Record<string,any>>({});
  const [features, setFeatures] = useState({ product_id: 'P001', store_id: 'S001', avg_monthly_sales: '10000', last_week_sales: '2000', promotion_flag: '0', month: '6' });
  const [result, setResult] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchModelInfo('/sales-prediction/info').then(setInfo).catch(() => {});
  }, []);

  const predict = async () => {
    setLoading(true); setResult('');
    try {
      const res = await fetch('/api/v1/sales-prediction/predict', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ features: {
          ...features,
          avg_monthly_sales: parseFloat(features.avg_monthly_sales) || 0,
          last_week_sales: parseFloat(features.last_week_sales) || 0,
          promotion_flag: parseInt(features.promotion_flag) || 0,
          month: parseInt(features.month) || 1,
        }}),
      });
      const data = await res.json();
      if (data.success) {
        setResult(`预测下周销售额: ${data.result.predicted_sales.toFixed(2)} 元\n使用特征数量: ${data.result.features_used}`);
      } else {
        setResult(`预测失败: ${data.detail || '未知错误'}`);
      }
    } catch (e: any) { setResult(`请求失败: ${e.message}`); }
    setLoading(false);
  };

  const set = (k: string, v: string) => setFeatures(prev => ({ ...prev, [k]: v }));

  return (
    <div>
      <h2 className="text-lg font-bold mb-1">📈 电商销售预测</h2>
      <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">基于 XGBoost 机器学习模型</p>
      <div className="grid grid-cols-4 gap-3 mb-5 max-md:grid-cols-2">
        {[
          { label: '算法', value: info.model_type || 'XGBoost' },
          { label: '类型', value: '回归预测' },
          { label: '输入', value: info.input_features || '多维特征' },
          { label: '输出', value: '连续值' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-3">
            <div className="text-xs text-slate-400">{c.label}</div>
            <div className="text-sm font-semibold">{c.value}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-3 max-md:grid-cols-1">
        {[
          { k: 'product_id', label: '产品ID', placeholder: 'P001' },
          { k: 'store_id', label: '店铺ID', placeholder: 'S001' },
          { k: 'avg_monthly_sales', label: '月均销售额', placeholder: '10000', type: 'number' },
          { k: 'last_week_sales', label: '上周销售额', placeholder: '2000', type: 'number' },
          { k: 'promotion_flag', label: '促销(0/1)', placeholder: '0' },
          { k: 'month', label: '月份(1-12)', placeholder: '6', type: 'number' },
        ].map(f => (
          <div key={f.k} className="glass rounded-xl p-3">
            <label className="text-xs text-slate-500 block mb-1">{f.label}</label>
            <input value={(features as any)[f.k]} onChange={e => set(f.k, e.target.value)}
              placeholder={f.placeholder} type={f.type || 'text'}
              className="w-full bg-transparent text-sm outline-none" />
          </div>
        ))}
      </div>

      <div className="flex gap-3 mt-4">
        <button onClick={predict} disabled={loading}
          className="gradient-brand text-white px-5 py-2.5 rounded-xl text-sm font-medium disabled:opacity-40 transition-all">
          {loading ? '预测中...' : '🔮 开始预测'}
        </button>
        <button onClick={() => { setFeatures({ product_id:'P001', store_id:'S001', avg_monthly_sales:'10000', last_week_sales:'2000', promotion_flag:'0', month:'6' }); setResult(''); }}
          className="glass px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-white/80 transition-all">
          🗑️ 清空
        </button>
      </div>
      {result && (
        <div className="mt-4 glass rounded-xl p-4">
          <h3 className="font-bold text-sm mb-1">📊 预测结果</h3>
          <pre className="text-sm whitespace-pre-wrap">{result}</pre>
        </div>
      )}
    </div>
  );
}
