import { createContext, useContext, useMemo, useState } from "react";
import type { HTMLAttributes, ReactNode } from "react";

type TabsContextValue = {
  value: string;
  setValue: (value: string) => void;
};

const TabsContext = createContext<TabsContextValue | null>(null);

type TabsProps = {
  defaultValue: string;
  value?: string;
  onValueChange?: (value: string) => void;
  className?: string;
  children: ReactNode;
};

const Tabs = ({ defaultValue, value, onValueChange, className = "", children }: TabsProps) => {
  const [internalValue, setInternalValue] = useState(defaultValue);
  const resolvedValue = value ?? internalValue;

  const context = useMemo(
    () => ({
      value: resolvedValue,
      setValue: (next: string) => {
        if (value === undefined) {
          setInternalValue(next);
        }
        onValueChange?.(next);
      },
    }),
    [onValueChange, resolvedValue, value],
  );

  return (
    <TabsContext.Provider value={context}>
      <div className={className}>{children}</div>
    </TabsContext.Provider>
  );
};

const TabsList = ({ className = "", ...props }: HTMLAttributes<HTMLDivElement>) => (
  <div role="tablist" className={className} {...props} />
);

type TabsTriggerProps = HTMLAttributes<HTMLButtonElement> & {
  value: string;
};

const TabsTrigger = ({ className = "", value, onClick, ...props }: TabsTriggerProps) => {
  const context = useContext(TabsContext);
  const active = context?.value === value;

  return (
    <button
      type="button"
      role="tab"
      aria-selected={active}
      data-state={active ? "active" : "inactive"}
      className={className}
      onClick={(event) => {
        context?.setValue(value);
        onClick?.(event);
      }}
      {...props}
    />
  );
};

type TabsContentProps = HTMLAttributes<HTMLDivElement> & {
  value: string;
};

const TabsContent = ({ className = "", value, children, ...props }: TabsContentProps) => {
  const context = useContext(TabsContext);
  if (!context || context.value !== value) {
    return null;
  }

  return (
    <div role="tabpanel" className={className} {...props}>
      {children}
    </div>
  );
};

export { Tabs, TabsList, TabsTrigger, TabsContent };
