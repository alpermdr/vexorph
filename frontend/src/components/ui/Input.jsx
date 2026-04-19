import React, { forwardRef } from 'react';
import styles from './Input.module.css';

const Input = forwardRef(function Input(
  { label, error, icon, type = 'text', className = '', ...props },
  ref
) {
  return (
    <div className={`${styles.wrapper} ${className}`}>
      {label && <label className={styles.label}>{label}</label>}
      <div className={styles.inputWrap}>
        {icon && (
          <span className={`material-symbols-outlined ${styles.icon}`}>{icon}</span>
        )}
        <input
          ref={ref}
          type={type}
          className={`${styles.input} ${icon ? styles.withIcon : ''} ${error ? styles.hasError : ''}`}
          {...props}
        />
      </div>
      {error && <p className={styles.error}>{error}</p>}
    </div>
  );
});

export default Input;
