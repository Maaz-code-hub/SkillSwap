import React, { useRef, useState } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { X, Printer, Download, QrCode, IndianRupee, Check, Copy } from 'lucide-react';

export default function QrPosterModal({ shop, initialTab = 'poster', amount = 0, onClose }) {
  const [tab, setTab] = useState(initialTab);
  const [copied, setCopied] = useState(false);
  const svgWrapRef = useRef(null);

  if (!shop) return null;

  const shopUrl = `${window.location.origin}/shop/${shop.slug}`;
  const upiAmount = amount > 0 ? `&am=${amount}` : '';
  const upiUri = `upi://pay?pa=${encodeURIComponent(shop.upi_id)}&pn=${encodeURIComponent(
    shop.vendor_name
  )}${upiAmount}&cu=INR`;

  const handleCopy = (val) => {
    navigator.clipboard?.writeText(val);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleDownloadSvg = () => {
    const svgEl = svgWrapRef.current?.querySelector('svg');
    if (!svgEl) return;
    const serializer = new XMLSerializer();
    const svgBlob = new Blob([serializer.serializeToString(svgEl)], {
      type: 'image/svg+xml;charset=utf-8',
    });
    const url = URL.createObjectURL(svgBlob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${shop.slug}-${tab}-qr.svg`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
      <div className="street-card max-w-lg w-full overflow-hidden my-auto">
        <div className="no-print flex items-center justify-between px-5 py-3.5 bg-slate-950 text-white">
          <div className="flex items-center gap-2 font-display font-bold">
            <QrCode className="w-5 h-5 text-[#FF5500]" />
            <span>Shop QR & UPI Kit — {shop.vendor_name}</span>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-slate-800 text-slate-300 hover:text-white"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="no-print flex border-b-2 border-slate-900 bg-slate-100">
          <button
            onClick={() => setTab('poster')}
            className={`flex-1 py-2.5 text-sm font-bold flex items-center justify-center gap-1.5 ${
              tab === 'poster' ? 'bg-white text-slate-950 border-r-2 border-slate-900' : 'text-slate-600'
            }`}
          >
            <QrCode className="w-4 h-4 text-[#FF5500]" />
            Printable Shop QR Poster
          </button>
          <button
            onClick={() => setTab('upi')}
            className={`flex-1 py-2.5 text-sm font-bold flex items-center justify-center gap-1.5 ${
              tab === 'upi' ? 'bg-white text-slate-950 border-l-2 border-slate-900' : 'text-slate-600'
            }`}
          >
            <IndianRupee className="w-4 h-4 text-emerald-600" />
            UPI Instant Pay QR
          </button>
        </div>

        <div className="p-5 sm:p-6">
          {tab === 'poster' ? (
            <div className="print-only-poster border-2 border-slate-900 rounded-2xl overflow-hidden bg-[#FAF8F5]">
              <div className="bg-[#FF5500] text-white px-5 py-4 border-b-2 border-slate-900 text-center">
                <p className="text-[11px] font-extrabold uppercase tracking-widest opacity-90">
                  Scan for Live Menu · WhatsApp Order
                </p>
                <h3 className="font-display text-2xl font-extrabold mt-0.5">{shop.vendor_name}</h3>
                <p className="text-xs font-semibold opacity-95 mt-0.5">{shop.landmark}</p>
              </div>

              <div className="p-5 flex flex-col items-center text-center bg-white">
                <div
                  ref={svgWrapRef}
                  className="p-4 bg-white border-2 border-slate-900 rounded-2xl shadow-street-sm"
                >
                  <QRCodeSVG value={shopUrl} size={188} level="H" includeMargin={false} />
                </div>

                <div className="mt-4 space-y-1">
                  <p className="text-sm font-extrabold text-slate-950">
                    English · ಕನ್ನಡ · हिंदी Digital Storefront
                  </p>
                  <p className="text-xs font-semibold text-slate-600">
                    ಡಿಜಿಟಲ್ ಮೆನುಗಾಗಿ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ · डिजिटल मेन्यू के लिए स्कैन करें
                  </p>
                </div>

                <div className="mt-3 px-3 py-1.5 rounded-full bg-amber-100 border border-slate-900 text-xs font-bold text-slate-900">
                  {shop.promo_banner_en}
                </div>
              </div>

              <div className="px-4 py-2.5 bg-slate-950 text-white text-[11px] font-semibold flex items-center justify-between">
                <span>UPI: {shop.upi_id}</span>
                <span>Digitized via SkillSwap Street · KLS GIT</span>
              </div>
            </div>
          ) : (
            <div className="border-2 border-slate-900 rounded-2xl p-5 bg-emerald-50 text-center flex flex-col items-center">
              <span className="px-3 py-1 rounded-full bg-emerald-300 border border-slate-900 text-xs font-extrabold uppercase">
                Verified Merchant UPI QR
              </span>
              <h3 className="font-display text-xl font-bold mt-2 text-slate-950">
                Pay {shop.vendor_name}
              </h3>
              {amount > 0 && (
                <p className="text-2xl font-extrabold text-emerald-700 mt-1">₹{amount}</p>
              )}
              <div
                ref={svgWrapRef}
                className="mt-4 p-4 bg-white border-2 border-slate-900 rounded-2xl shadow-street-sm"
              >
                <QRCodeSVG value={upiUri} size={192} level="H" />
              </div>
              <p className="mt-3 text-xs font-bold text-slate-700">
                UPI ID: <span className="font-mono text-slate-950">{shop.upi_id}</span>
              </p>
              <a
                href={upiUri}
                className="mt-3 street-btn bg-emerald-500 hover:bg-emerald-600 text-white px-4 py-2 text-xs"
              >
                Open UPI App (GPay / PhonePe / Paytm)
              </a>
            </div>
          )}

          <div className="no-print mt-4 flex flex-wrap gap-2">
            <button
              onClick={() => window.print()}
              className="street-btn flex-1 bg-slate-950 text-white px-4 py-2.5 text-sm hover:bg-slate-800"
            >
              <Printer className="w-4 h-4" />
              Print Poster
            </button>
            <button
              onClick={handleDownloadSvg}
              className="street-btn flex-1 bg-white text-slate-950 px-4 py-2.5 text-sm hover:bg-slate-100"
            >
              <Download className="w-4 h-4" />
              Save QR SVG
            </button>
            <button
              onClick={() => handleCopy(tab === 'poster' ? shopUrl : shop.upi_id)}
              className="street-btn bg-amber-200 text-slate-950 px-3.5 py-2.5 text-sm hover:bg-amber-300"
            >
              {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              {copied ? 'Copied' : 'Copy'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
