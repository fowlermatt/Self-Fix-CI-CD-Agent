import { execa } from 'execa';
import chalk from 'chalk';

export async function runBuild(command: string) {
  console.log(chalk.blue(`running ${command}`));
  try {
    // if shell true is important for passing arguments correctly

    const { stdout } = await execa(command, { shell: true, all: true });
    console.log(chalk.green("build passed"));
    return { success: true, logs: stdout };
  } catch (error: any) {
    console.log(chalk.red("build failed"));

    // attaches stdout/stderr to the error object
    return { success: false, logs: error.all as string };
  }
}