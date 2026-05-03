import type { ReactNode } from "react";

const TooltipProvider = ({ children }: { children: ReactNode }) => <>{children}</>;
const Tooltip = ({ children }: { children: ReactNode }) => <>{children}</>;
const TooltipTrigger = ({ children }: { children: ReactNode }) => <>{children}</>;
const TooltipContent = ({ children }: { children: ReactNode }) => <>{children}</>;

export { TooltipProvider, Tooltip, TooltipTrigger, TooltipContent };
