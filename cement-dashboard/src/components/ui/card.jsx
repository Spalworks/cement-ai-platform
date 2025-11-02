export const Card = ({ children, className }) => (
  <div className={`rounded-xl border bg-white p-4 shadow-sm ${className || ""}`}>
    {children}
  </div>
);

export const CardContent = ({ children }) => <div>{children}</div>;
