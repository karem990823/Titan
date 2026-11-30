interface PageHeaderProps {
  title: string;
  subtitle?: string;
}

function PageHeader({ title, subtitle }: PageHeaderProps) {
  return (
    <div className="mb-gap-lg">
      <div className="flex items-center gap-gap-xs">
        <div className="w-1.5 h-8 bg-gradient-to-b from-primary-container to-secondary rounded-full" />
        <h1 className="font-headline-md text-headline-md uppercase text-on-secondary-fixed m-0">{title}</h1>
      </div>
      {subtitle && <p className="text-on-surface-variant font-body-sm text-body-sm mt-1 ml-gap-sm">{subtitle}</p>}
    </div>
  );
}

export default PageHeader;
