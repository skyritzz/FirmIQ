import { highlightCitations } from '../../lib/utils';

interface StreamingTextProps {
  text: string;
}

export default function StreamingText({ text }: StreamingTextProps) {
  return (
    <div className="text-sm leading-relaxed text-firmiq-text-primary whitespace-pre-wrap">
      <span
        dangerouslySetInnerHTML={{
          __html: highlightCitations(text),
        }}
      />
      <span className="streaming-cursor" />
    </div>
  );
}
