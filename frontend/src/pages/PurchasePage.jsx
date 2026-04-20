import React from 'react';
import Button from '../components/ui/Button';
import styles from './PurchasePage.module.css';

const TIERS = [
  {
    id: 'starter',
    name: 'Starter',
    credits: '1,000,000',
    price: '$29',
    description: 'Perfect for small projects and individual developers.',
    features: [
      '1M Credit Allocation',
      'Standard Support',
      'Economic Models (1x Credits)',
      'Single User License'
    ],
    checkoutUrl: 'https://vexorph.lemonsqueezy.com/checkout/buy/starter-tier'
  },
  {
    id: 'plus',
    name: 'Plus',
    credits: '5,000,000',
    price: '$79',
    description: 'Optimized for teams and heavy orchestration workloads.',
    features: [
      '5M Credit Allocation',
      'Priority Email Support',
      'Strategic Model Routing',
      'Premium Models (15x Credits)',
      'Advanced Analytics'
    ],
    checkoutUrl: 'https://vexorph.lemonsqueezy.com/checkout/buy/plus-tier',
    popular: true
  },
  {
    id: 'pro',
    name: 'Pro',
    credits: '10,000,000',
    price: '$149',
    description: 'Enterprise-grade capacity for large scale AI deployments.',
    features: [
      '10M Credit Allocation',
      '24/7 Dedicated Support',
      'Custom Model Topologies',
      'Unlimited Team Members',
      'Includes 1M Premium Tokens'
    ],
    checkoutUrl: 'https://vexorph.lemonsqueezy.com/checkout/buy/pro-tier'
  }
];

export default function PurchasePage() {
  const handlePurchase = (url) => {
    // If Lemon Squeezy script is loaded, use the overlay
    if (window.LemonSqueezy) {
      window.LemonSqueezy.Url.Open(url);
    } else {
      // Fallback to new tab
      window.open(url, '_blank');
    }
  };

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>Refill Credits</h1>
        <p className={styles.subtitle}>Choose a credit tier to extend your orchestration capacity.</p>
      </header>

      <div className={styles.grid}>
        {TIERS.map((tier) => (
          <div key={tier.id} className={`${styles.card} ${tier.popular ? styles.popular : ''}`}>
            {tier.popular && <div className={styles.badge}>Most Popular</div>}
            
            <div className={styles.cardHeader}>
              <h2 className={styles.tierName}>{tier.name}</h2>
              <div className={styles.priceWrap}>
                <span className={styles.price}>{tier.price}</span>
                <span className={styles.tokenCount}>/ {tier.credits} credits</span>
              </div>
            </div>

            <p className={styles.description}>{tier.description}</p>

            <ul className={styles.featureList}>
              {tier.features.map((feature, i) => (
                <li key={i}>
                  <span className="material-symbols-outlined">check_circle</span>
                  {feature}
                </li>
              ))}
            </ul>

            <Button 
              fullWidth 
              variant={tier.popular ? 'primary' : 'secondary'}
              size="lg"
              onClick={() => handlePurchase(tier.checkoutUrl)}
              icon="shopping_cart"
            >
              Purchase Now
            </Button>
          </div>
        ))}
      </div>

      <div className={styles.multiplierTable}>
        <h3>Credit Usage Multipliers</h3>
        <div className={styles.tableGrid}>
          <div className={styles.tableRow}>
            <span>Economic Models (Llama 3, Gemini Flash, GPT-4o-mini)</span>
            <strong>1 Token = 1 Credit</strong>
          </div>
          <div className={styles.tableRow}>
            <span>Premium Models (GPT-4o, Claude 3.5 Sonnet)</span>
            <strong>1 Token = 15 Credits</strong>
          </div>
        </div>
      </div>

      <footer className={styles.footer}>
        <div className={styles.secureBadge}>
          <span className="material-symbols-outlined">lock</span>
          Secure Checkout by Lemon Squeezy
        </div>
        <p>Credits are credited immediately to your system key after purchase. Premium models consume credits faster.</p>
      </footer>
    </div>
  );
}
