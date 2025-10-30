import {NextResponse} from 'next/server';
import {createReadStream, statSync} from 'fs';
import path from 'path';
import {Readable} from 'stream';

export async function GET() {
  const filePath = path.join(process.cwd(), 'public', 'video', 'dissolution.mp4');

  const stats = statSync(filePath);
  const stream = createReadStream(filePath);

  const webStream = Readable.toWeb(stream) as ReadableStream;

  return new NextResponse(webStream, {
    status: 200,
    headers: {
      'Content-Type': 'video/mp4',
      'Content-Length': stats.size.toString(),
      'Cache-Control': 'public, max-age=31536000, immutable',
      'Content-Disposition': 'attachment; filename="dissolution-experiment.mp4"'
    }
  });
}
