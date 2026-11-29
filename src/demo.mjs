import {createHash} from 'node:crypto';
import {canonical,index} from './sisw.mjs';
const record={id:'demo:claim',project:'demo',kind:'claim',body:'Synthetic demonstration only',revision:1,status:'proposed',sources:['fixture:demo']};
const graph={records:[record],relations:[]};const data=canonical(graph);console.log(JSON.stringify({sha256:createHash('sha256').update(data,'utf8').digest('hex'),index:index(JSON.parse(data))},null,2));
