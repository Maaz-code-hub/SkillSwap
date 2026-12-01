import React, { useEffect, useMemo, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  MapPin,
  Clock,
  ShoppingBag,
  Plus,
  Minus,
  MessageCircle,
  QrCode,
  IndianRupee,
  ArrowLeft,
  Sparkles,
  CheckCircle2,
  Eye,
} from 'lucide-react';
import { api } from '../api/client';
import QrPosterModal from './QrPosterModal';

const LANG_LABELS = [
  { code: 'en', label: 'English' },
  { code: 'kn', label: 'ಕನ್ನಡ' },
  { code: 'hi', label: 'हिंदी' },
];

export default function StorefrontPage() {
  const { slug } = useParams();
  const [shop, setShop] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [lang, setLang] = useState('en');
  const [cart, setCart] = useState({});
  const [customerNote, setCustomerNote] = useState('Pickup near KLS GIT Gate in 15 mins');
  const [modalMode, setModalMode] = useState(null); // null | 'poster' | 'upi'
  const [orderSentBanner, setOrderSentBanner] = useState(false);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        setLoading(true);
        const data = await api.getStorefront(slug);
        if (active) {
          setShop(data);
          setError('');
        }
      } catch (err) {
        if (active) setError(err.message || 'Storefront not found');
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, [slug]);

  const updateQty = (itemId, delta) => {
    setCart((prev) => {
      const nextQty = Math.max(0, (prev[itemId] || 0) + delta);
      if (nextQty === 0) {
        const copy = { ...prev };
        delete copy[itemId];
        return copy;
      }
      return { ...prev, [itemId]: nextQty };
    });
  };

  const cartSummary = useMemo(() => {
    if (!shop) return { lines: [], total: 0, count: 0 };
    const lines = [];
    let total = 0;
    let count = 0;
    for (const item of shop.items) {
      const qty = cart[item.id] || 0;
      if (qty > 0) {
        lines.push({ item, qty, subtotal: qty * item.price_inr });
        total += qty * item.price_inr;
        count += qty;
      }
    }
    return { lines, total, count };
  }, [shop, cart]);

  const groupedItems = useMemo(() => {
    if (!shop) return {};
    const groups = {};
    for (const item of shop.items) {
      const cat =
        lang === 'kn' ? item.category_kn : lang === 'hi' ? item.category_hi : item.category_en;
      if (!groups[cat]) groups[cat] = [];
      groups[cat].push(item);
    }
    return groups;
  }, [shop, lang]);

  const handleWhatsAppOrder = async () => {
    if (!shop || cartSummary.count === 0) return;

    try {
      const tracked = await api.trackOrderClick(shop.slug);
      setShop((prev) =>
        prev ? { ...prev, whatsapp_order_clicks: tracked.whatsapp_order_clicks } : prev
      );
    } catch {
      // non-blocking metric tracking
    }

    const itemLines = cartSummary.lines
      .map(({ item, qty, subtotal }) => `• ${qty}x ${item.name_en} (₹${subtotal})`)
      .join('\n');

    const msg =
      `Namaskara *${shop.vendor_name}*! New SkillSwap Street order:\n\n` +
      `${itemLines}\n\n` +
      `*Total: ₹${cartSummary.total}*\n` +
      `UPI ID: ${shop.upi_id}\n` +
      `Note: ${customerNote}\n` +
      `Storefront: ${window.location.href}`;

    const cleanPhone = (shop.whatsapp_number || '919845011223').replace(/\D/g, '');
    const waUrl = `https://wa.me/${cleanPhone}?text=${encodeURIComponent(msg)}`;
    setOrderSentBanner(true);
    window.open(waUrl, '_blank', 'noopener,noreferrer');
  };

  if (loading) {
    return (
      <div className="max-w-xl mx-auto px-4 py-12">
        <div className="street-card p-8 animate-pulse h-80 bg-slate-100" />
      </div>
    );
  }

  if (error || !shop) {
    return (
      <div className="max-w-xl mx-auto px-4 py-12 text-center space-y-4">
        <div className="street-card p-8 space-y-3">
          <h1 className="font-display text-2xl font-bold">Storefront Unavailable</h1>
          <p className="text-sm text-slate-600">{error}</p>
          <Link to="/" className="street-btn bg-[#FF5500] text-white px-4 py-2 text-sm">
            Back to Rescue Board
          </Link>
        </div>
      </div>
    );
  }

  const tagline =
    lang === 'kn' ? shop.tagline_kn : lang === 'hi' ? shop.tagline_hi : shop.tagline_en;
  const promo =
    lang === 'kn'
      ? shop.promo_banner_kn
      : lang === 'hi'
      ? shop.promo_banner_hi
      : shop.promo_banner_en;

  return (
    <div className="max-w-2xl mx-auto px-4 pt-4 pb-36 space-y-4">
      <div className="no-print flex items-center justify-between gap-2">
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 text-xs font-extrabold text-slate-700 hover:text-slate-950"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to Sprint Board
        </Link>

        {/* Regional Language Toggle */}
        <div className="inline-flex rounded-xl border-2 border-slate-900 bg-white overflow-hidden shadow-street-sm">
          {LANG_LABELS.map((l) => (
            <button
              key={l.code}
              onClick={() => setLang(l.code)}
              className={`px-3 py-1.5 text-xs font-extrabold transition ${
                lang === l.code ? 'bg-slate-950 text-white' : 'text-slate-700 hover:bg-slate-100'
              }`}
            >
              {l.label}
            </button>
          ))}
        </div>
      </div>

      {/* Mobile Storefront Header Card */}
      <section className="street-card overflow-hidden">
        <div
          className="p-5 sm:p-6 text-white border-b-2 border-slate-900"
          style={{ backgroundColor: shop.accent_color || '#FF5500' }}
        >
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <div className="flex items-center gap-1.5 flex-wrap">
              <span className="px-2.5 py-0.5 rounded-full bg-slate-950/85 text-white text-[11px] font-extrabold uppercase">
                {shop.category}
              </span>
              <span className="px-2.5 py-0.5 rounded-full bg-emerald-300 text-slate-950 text-[11px] font-extrabold border border-slate-900">
                {shop.visibility_score > shop.initial_visibility_score
                  ? `Rescue Score: ${shop.initial_visibility_score} → ${shop.visibility_score} (+${
                      shop.visibility_score - shop.initial_visibility_score
                    })`
                  : `Digital Score: ${shop.visibility_score}/100`}
              </span>
            </div>
            <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-white text-slate-950 text-[11px] font-extrabold border border-slate-900">
              <Eye className="w-3 h-3" /> {shop.view_count} views · {shop.whatsapp_order_clicks} orders
            </span>
          </div>

          <h1 className="font-display text-2xl sm:text-3xl font-extrabold leading-tight">
            {shop.vendor_name}
          </h1>
          <p className="text-sm font-semibold text-white/95 mt-1">{tagline}</p>

          <div className="flex flex-wrap gap-3 mt-3 text-xs font-bold text-white/95">
            <span className="inline-flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5" /> {shop.landmark}
            </span>
            <span className="inline-flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" /> {shop.open_hours}
            </span>
          </div>
        </div>

        {/* Student Promo Strip + Action Buttons */}
        <div className="p-4 bg-amber-100 border-b-2 border-slate-900 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5">
          <div className="flex items-center gap-2 text-xs sm:text-sm font-extrabold text-slate-950">
            <Sparkles className="w-4 h-4 text-[#FF5500] shrink-0" />
            <span>{promo}</span>
          </div>
          <div className="flex gap-2 shrink-0">
            <button
              onClick={() => setModalMode('poster')}
              className="street-btn bg-white text-slate-950 px-3 py-1.5 text-xs"
            >
              <QrCode className="w-3.5 h-3.5 text-[#FF5500]" />
              Shop QR Poster
            </button>
            <button
              onClick={() => setModalMode('upi')}
              className="street-btn bg-emerald-400 text-slate-950 px-3 py-1.5 text-xs"
            >
              <IndianRupee className="w-3.5 h-3.5" />
              Pay UPI
            </button>
          </div>
        </div>

        <div className="px-4 py-2.5 bg-white text-xs font-bold text-slate-600 flex items-center justify-between">
          <span>Proprietor: {shop.owner_name}</span>
          <span>
            {shop.squad_name
              ? `Digitized by Squad ${shop.squad_name}`
              : 'AI-Scaffolded Storefront Preview'}
          </span>
        </div>
      </section>

      {orderSentBanner && (
        <div className="street-card bg-emerald-100 p-3.5 flex items-center gap-2 text-xs font-extrabold text-emerald-950">
          <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0" />
          <span>
            WhatsApp order message prepared & impact click recorded! You can also pay instantly via
            UPI QR.
          </span>
        </div>
      )}

      {/* Categorized Item List */}
      <div className="space-y-4">
        {Object.entries(groupedItems).map(([categoryLabel, items]) => (
          <section key={categoryLabel} className="street-card p-4 sm:p-5 space-y-3">
            <h2 className="font-display text-lg font-extrabold text-slate-950 border-b-2 border-slate-900/10 pb-2">
              {categoryLabel}
            </h2>
            <div className="divide-y divide-slate-200">
              {items.map((item) => {
                const itemName =
                  lang === 'kn' ? item.name_kn : lang === 'hi' ? item.name_hi : item.name_en;
                const qty = cart[item.id] || 0;
                return (
                  <div key={item.id} className="py-3 first:pt-1 last:pb-1 flex items-center justify-between gap-3">
                    <div className="space-y-0.5">
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="font-bold text-sm sm:text-base text-slate-950">
                          {itemName}
                        </span>
                        {item.popular && (
                          <span className="px-2 py-0.5 rounded-full bg-orange-100 border border-orange-500 text-[10px] font-extrabold text-orange-900">
                            CAMPUS HIT
                          </span>
                        )}
                      </div>
                      {item.description_en && (
                        <p className="text-xs text-slate-600">{item.description_en}</p>
                      )}
                      <div className="font-display font-extrabold text-base text-slate-950 pt-0.5">
                        ₹{item.price_inr}
                      </div>
                    </div>

                    <div className="shrink-0">
                      {qty === 0 ? (
                        <button
                          onClick={() => updateQty(item.id, 1)}
                          className="street-btn bg-white hover:bg-orange-50 text-slate-950 px-3.5 py-1.5 text-xs"
                        >
                          <Plus className="w-3.5 h-3.5 text-[#FF5500]" />
                          Add
                        </button>
                      ) : (
                        <div className="inline-flex items-center border-2 border-slate-900 rounded-xl bg-slate-950 text-white overflow-hidden shadow-street-sm">
                          <button
                            onClick={() => updateQty(item.id, -1)}
                            className="p-2 hover:bg-slate-800"
                            aria-label="Decrease quantity"
                          >
                            <Minus className="w-3.5 h-3.5" />
                          </button>
                          <span className="px-2.5 text-xs font-extrabold">{qty}</span>
                          <button
                            onClick={() => updateQty(item.id, 1)}
                            className="p-2 hover:bg-slate-800"
                            aria-label="Increase quantity"
                          >
                            <Plus className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </section>
        ))}
      </div>

      {/* Sticky WhatsApp Order Builder Bar */}
      {cartSummary.count > 0 && (
        <div className="fixed bottom-16 md:bottom-4 left-4 right-4 z-40 max-w-2xl mx-auto">
          <div className="street-card bg-slate-950 text-white p-4 space-y-2.5 shadow-street-lg">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <ShoppingBag className="w-5 h-5 text-[#FF8C42]" />
                <span className="font-bold text-sm">
                  {cartSummary.count} item{cartSummary.count > 1 ? 's' : ''} ·{' '}
                  <strong className="text-lg">₹{cartSummary.total}</strong>
                </span>
              </div>
              <button
                onClick={() => setModalMode('upi')}
                className="px-3 py-1.5 rounded-lg bg-emerald-400 text-slate-950 text-xs font-extrabold flex items-center gap-1"
              >
                <IndianRupee className="w-3.5 h-3.5" />
                UPI QR ₹{cartSummary.total}
              </button>
            </div>

            <div className="flex flex-col sm:flex-row gap-2">
              <input
                type="text"
                value={customerNote}
                onChange={(e) => setCustomerNote(e.target.value)}
                placeholder="Pickup / Hostel room note..."
                className="flex-1 px-3 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-white placeholder:text-slate-400"
              />
              <button
                onClick={handleWhatsAppOrder}
                className="street-btn bg-[#25D366] hover:bg-[#1ebe5b] text-slate-950 px-4 py-2.5 text-sm shrink-0"
              >
                <MessageCircle className="w-4 h-4" />
                Order on WhatsApp
              </button>
            </div>
          </div>
        </div>
      )}

      {modalMode && (
        <QrPosterModal
          shop={shop}
          initialTab={modalMode}
          amount={cartSummary.total}
          onClose={() => setModalMode(null)}
        />
      )}
    </div>
  );
}
