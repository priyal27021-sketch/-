import express from 'express';
import cors from 'cors';
import { Server as SocketIOServer } from 'socket.io';
import http from 'http';
import dotenv from 'dotenv';

dotenv.config();

const app = express();
app.use(cors());
app.use(express.json());

// Basic health‑check route
app.get('/health', (_, res) => {
  res.status(200).json({ status: 'ok' });
});

import authRoutes from './routes/auth';
import postRoutes from './routes/posts';
app.use('/api/auth', authRoutes);
app.use('/api/posts', postRoutes);

// Placeholder for future API routes

const server = http.createServer(app);
const io = new SocketIOServer(server, {
  cors: { origin: '*', methods: ['GET', 'POST'] },
});

io.on('connection', (socket) => {
  console.log(`Socket connected: ${socket.id}`);
  // Clients can subscribe to `user:${id}` and `feed:${id}` channels via socket.io‑client.
});

const PORT = process.env.PORT || 4000;
server.listen(PORT, () => {
  console.log(`Backend listening on http://localhost:${PORT}`);
});