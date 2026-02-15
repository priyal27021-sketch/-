import express from 'express';

const router = express.Router();
interface Post { id: string; userId: string; content: string; createdAt: Date }
const posts: Record<string,Post> = {};

router.post('/', (req,res)=>{
  const {userId,content}=req.body;
  if(!userId||!content) return res.status(400).json({error:'Missing fields'});
  const id=Math.random().toString(36).substring(2);
  const post:{id:string,userId:string,content:string,createdAt:Date}={id,userId,content,createdAt:new Date()};
  posts[id]=post;
  res.status(201).json(post);
});

router.get('/', (_req,res)=>{res.json(Object.values(posts))});

export default router;